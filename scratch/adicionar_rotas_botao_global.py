with open("web_app.py", "r", encoding="utf-8") as f:
    code = f.read()

rotas_botao_global = '''
# =============================================================================
# ROTAS DO BOTÃO GLOBAL "+": TRANSFERÊNCIAS E RECORRÊNCIAS
# =============================================================================

@app.post("/api/transferencias")
async def api_criar_transferencia(
    conta_origem_id: int = Form(...),
    conta_destino_id: int = Form(...),
    valor: Any = Form(...),
    data: str = Form(...),
    descricao: Optional[str] = Form("")
):
    """
    Executa transferência financeira interna entre contas de saldo:
    - Debita a conta de origem e credita a conta de destino.
    - Afeta o saldo bancário de cada conta, mas anula-se no saldo consolidado livre.
    - Não gera duplicidade de receita ou despesa externa.
    """
    valor_num = converter_valor_monetario(valor)
    if valor_num <= 0:
        return JSONResponse(status_code=400, content={"status": "erro", "sucesso": False, "erro": "Valor deve ser maior que zero."})
    if int(conta_origem_id) == int(conta_destino_id):
        return JSONResponse(status_code=400, content={"status": "erro", "sucesso": False, "erro": "Conta de origem e conta de destino não podem ser a mesma."})

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, nome FROM contas_config WHERE id = ?", (conta_origem_id,))
        r_orig = cur.fetchone()
        cur.execute("SELECT id, nome FROM contas_config WHERE id = ?", (conta_destino_id,))
        r_dest = cur.fetchone()
        if not r_orig or not r_dest:
            return JSONResponse(status_code=404, content={"status": "erro", "sucesso": False, "erro": "Conta de origem ou destino não encontrada."})

        desc = (descricao or f"Transferência de {r_orig['nome']} para {r_dest['nome']}").strip()
        data_efetiva = str(data)[:10]

        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, conta, conta_id, conta_destino_id, pago, afeta_saldo_bancario, data_liquidacao)
            VALUES (?, ?, ?, 'transferencia', 'Transferência Interna', ?, ?, ?, 1, 1, ?)
        """, (data_efetiva, desc, valor_num, r_orig["nome"], conta_origem_id, conta_destino_id, data_efetiva))
        conn.commit()

        res_saldo = saldo_service.calcular_saldo_consolidado(conn)
        return {
            "status": "sucesso",
            "sucesso": True,
            "mensagem": f"Transferência de {formatar_moeda_br(valor_num)} de {r_orig['nome']} para {r_dest['nome']} realizada com sucesso!",
            "saldo_consolidado": float(res_saldo.get("saldo_consolidado", 0.0))
        }
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"status": "erro", "sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/recorrencias")
async def api_criar_recorrencia(
    descricao: str = Form(...),
    categoria: str = Form(...),
    valor: Any = Form(...),
    dia_vencimento: int = Form(...),
    conta: str = Form("Mercado Pago"),
    meses_duracao: int = Form(12),
    data_inicio: Optional[str] = Form(None)
):
    """
    Cadastra uma despesa recorrente mensal com vencimentos programados para os próximos meses:
    - Gera as ocorrências pendentes na tabela transações.
    - Permite controle determinístico sem estimativas fictícias.
    """
    valor_num = converter_valor_monetario(valor)
    if valor_num <= 0:
        return JSONResponse(status_code=400, content={"status": "erro", "sucesso": False, "erro": "Valor deve ser maior que zero."})

    dia = max(1, min(31, int(dia_vencimento)))
    meses = max(1, min(36, int(meses_duracao)))

    hoje = date.today()
    if data_inicio and len(str(data_inicio).strip()) >= 7:
        try:
            p = str(data_inicio).strip().split("-")
            ano_ini = int(p[0])
            mes_ini = int(p[1])
        except Exception:
            ano_ini, mes_ini = hoje.year, hoje.month
    else:
        ano_ini, mes_ini = hoje.year, hoje.month

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, nome FROM contas_config WHERE nome = ? OR id = ?", (conta, conta))
        r_c = cur.fetchone()
        cid = r_c["id"] if r_c else 1
        cnome = r_c["nome"] if r_c else "Mercado Pago"

        inseridas = 0
        ano_corrente, mes_corrente = ano_ini, mes_ini

        for _ in range(meses):
            ultimo_d = calendar.monthrange(ano_corrente, mes_corrente)[1]
            d_efetivo = min(dia, ultimo_d)
            dt_str = f"{ano_corrente}-{mes_corrente:02d}-{d_efetivo:02d}"

            # Verifica se já existe transação idêntica no mês para evitar duplicação
            cur.execute("""
                SELECT COUNT(*) FROM transacoes
                WHERE LOWER(TRIM(descricao)) = LOWER(TRIM(?))
                  AND tipo = 'despesa'
                  AND data LIKE ?
            """, (descricao.strip(), f"{ano_corrente}-{mes_corrente:02d}-%"))
            if cur.fetchone()[0] == 0:
                cur.execute("""
                    INSERT INTO transacoes (data, descricao, valor, tipo, categoria, conta, conta_id, pago, status_pagamento)
                    VALUES (?, ?, ?, 'despesa', ?, ?, ?, 0, 'pendente')
                """, (dt_str, descricao.strip(), valor_num, categoria.strip(), cnome, cid))
                inseridas += 1

            # Avança mês
            if mes_corrente == 12:
                mes_corrente = 1
                ano_corrente += 1
            else:
                mes_corrente += 1

        conn.commit()
        return {
            "status": "sucesso",
            "sucesso": True,
            "mensagem": f"Regra recorrente '{descricao.strip()}' cadastrada com sucesso! {inseridas} parcelas mensais programadas.",
            "qtd_inseridas": inseridas
        }
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"status": "erro", "sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.get("/api/recorrencias/listar")
async def api_listar_recorrencias():
    """Retorna lista de despesas recorrentes ativas baseada em descrições repetidas em meses futuros."""
    conn = conectar_db()
    try:
        cur = conn.cursor()
        hoje_str = date.today().strftime("%Y-%m-%d")
        cur.execute("""
            SELECT descricao, categoria, valor, conta, COUNT(*) as qtd_futuras, MIN(data) as proximo_vencimento
            FROM transacoes
            WHERE tipo = 'despesa' AND (pago = 0 OR pago IS NULL) AND data >= ?
            GROUP BY LOWER(TRIM(descricao)), valor
            HAVING COUNT(*) >= 1
            ORDER BY proximo_vencimento ASC
        """, (hoje_str,))
        rows = cur.fetchall()
        recorrencias = [
            {
                "descricao": r["descricao"],
                "categoria": r["categoria"],
                "valor": float(r["valor"] or 0.0),
                "conta": r["conta"],
                "qtd_futuras": r["qtd_futuras"],
                "proximo_vencimento": r["proximo_vencimento"]
            }
            for r in rows
        ]
        return {"sucesso": True, "recorrencias": recorrencias}
    finally:
        conn.close()
'''

if "@app.post(\"/api/transferencias\")" not in code:
    code += "\n\n" + rotas_botao_global.strip() + "\n"
    print("Rotas do Botão Global adicionadas com sucesso ao final de web_app.py!")

with open("web_app.py", "w", encoding="utf-8") as f:
    f.write(code)

