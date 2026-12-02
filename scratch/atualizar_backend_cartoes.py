import re

with open("web_app.py", "r", encoding="utf-8") as f:
    content = f.read()

# 1. Função criar_despesa_cartao e endpoint /api/cartoes/compras
codigo_funcao_e_endpoint = '''
def criar_despesa_cartao(conn: sqlite3.Connection, cartao_id: int, descricao: str, valor_total: float, data_compra: str, categoria: str, subcategoria: Optional[str] = "", responsavel: Optional[str] = None, parcelas: int = 1, fatura_destino: str = "atual") -> Tuple[bool, str, List[int]]:
    """Gera o lançamento ou série de parcelas de uma compra no cartão de crédito na tabela transacoes."""
    cur = conn.cursor()
    cur.execute("SELECT id, nome, dia_fechamento, dia_vencimento, titular FROM cartoes WHERE id = ?", (cartao_id,))
    crd = cur.fetchone()
    if not crd:
        return False, "Cartão de crédito não encontrado.", []

    nome_cartao = str(crd["nome"])
    dia_fech = int(crd["dia_fechamento"] or 1)
    dia_venc = int(crd["dia_vencimento"] or 7)
    titular_cartao = responsavel or (crd["titular"] if crd["titular"] else "Carlos")

    try:
        dt_c = datetime.datetime.strptime(str(data_compra)[:10], "%Y-%m-%d").date()
    except Exception:
        dt_c = date.today()

    parcelas_int = max(1, min(24, int(parcelas or 1)))
    fatura_dest_str = str(fatura_destino or "atual").strip().lower()

    deslocamento_inicial = 1 if fatura_dest_str == "proxima" else 0
    ano_base = dt_c.year
    mes_base = dt_c.month + deslocamento_inicial
    ano_base += (mes_base - 1) // 12
    mes_base = ((mes_base - 1) % 12) + 1

    val_parcela = round(valor_total / parcelas_int, 2)
    dif = round(valor_total - (val_parcela * parcelas_int), 2)
    val_1 = round(val_parcela + dif, 2)

    grupo = f"cartao_{cartao_id}_{int(datetime.datetime.now().timestamp())}" if parcelas_int > 1 else None
    subcat_str = (subcategoria or "").strip()
    ids_gerados = []

    for i in range(1, parcelas_int + 1):
        desloc = i - 1
        m_calc = mes_base + desloc
        ano_p = ano_base + ((m_calc - 1) // 12)
        mes_p = ((m_calc - 1) % 12) + 1
        max_d = calendar.monthrange(ano_p, mes_p)[1]
        dia_p = min(dia_venc, max_d)
        dt_venc = f"{ano_p:04d}-{mes_p:02d}-{dia_p:02d}"
        v_p = val_1 if i == 1 else val_parcela
        d_p = f"{descricao.strip()} ({i:02d}/{parcelas_int:02d})" if parcelas_int > 1 else descricao.strip()

        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, titular, numero_parcela, total_parcelas_compra, grupo_parcelamento, status_pagamento)
            VALUES (?, ?, ?, 'despesa', ?, ?, ?, ?, 0, 0, ?, ?, ?, ?, 'pendente')
        """, (dt_venc, d_p, v_p, categoria.strip(), subcat_str, nome_cartao, cartao_id, titular_cartao, i, parcelas_int, grupo))
        ids_gerados.append(cur.lastrowid)

    conn.commit()
    return True, f"Compra '{descricao.strip()}' de {formatar_moeda_br(valor_total)} registrada com sucesso no cartão {nome_cartao} ({parcelas_int}x)!", ids_gerados


@app.post("/api/cartoes/compras")
async def api_criar_compra_cartao(request: Request):
    """Endpoint dedicado para registrar compra no cartão de crédito com parcelamento e escolha de fatura."""
    conn = conectar_db()
    try:
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            data = await request.json()
        else:
            form = await request.form()
            data = dict(form)

        cartao_id_raw = data.get("cartao_id") or data.get("conta_id") or data.get("conta")
        if isinstance(cartao_id_raw, str) and cartao_id_raw.lower().startswith("cartao_"):
            cartao_id = int(cartao_id_raw.split("_")[1])
        else:
            cartao_id = int(cartao_id_raw or 0)

        if not cartao_id:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Selecione o cartão de crédito."})

        descricao = str(data.get("descricao") or "").strip()
        if not descricao:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Informe a descrição da compra."})

        valor_raw = data.get("valor") or data.get("valor_total") or 0
        valor_num = converter_valor_monetario(valor_raw)
        if valor_num <= 0:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "O valor da compra deve ser maior que zero."})

        data_compra = str(data.get("data") or data.get("data_compra") or date.today().strftime("%Y-%m-%d"))[:10]
        categoria = str(data.get("categoria") or "Cartão").strip()
        subcategoria = str(data.get("subcategoria") or "").strip()
        responsavel = str(data.get("responsavel") or data.get("titular") or "").strip() or None
        parcelas = int(data.get("parcelas") or 1)
        fatura_destino = str(data.get("fatura_destino") or "atual").strip().lower()

        ok, msg, ids = criar_despesa_cartao(
            conn=conn,
            cartao_id=cartao_id,
            descricao=descricao,
            valor_total=valor_num,
            data_compra=data_compra,
            categoria=categoria,
            subcategoria=subcategoria,
            responsavel=responsavel,
            parcelas=parcelas,
            fatura_destino=fatura_destino
        )

        if not ok:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": msg})

        return JSONResponse({
            "status": "sucesso",
            "sucesso": True,
            "success": True,
            "mensagem": msg,
            "cartao_id": cartao_id,
            "transacoes_ids": ids
        })
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()
'''

# Inserir endpoint logo após api_excluir_cartao
alvo_pos_excluir = 'return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})\n    finally:\n        conn.close()'
idx_pos = content.find(alvo_pos_excluir)
if idx_pos == -1:
    print("ERRO: Ponto de inserção após api_excluir_cartao não encontrado!")
else:
    fim_bloco = idx_pos + len(alvo_pos_excluir)
    content = content[:fim_bloco] + "\n" + codigo_funcao_e_endpoint + content[fim_bloco:]
    print("Sucesso: funcao e endpoint /api/cartoes/compras inseridos!")

# 2. Atualizar pagina_cartoes para passar categorias_despesa e responsaveis
alvo_context_cartoes = '''    return templates.TemplateResponse(
        request=request,
        name="cartoes.html",
        context={
            "cartoes": cartoes_dados,
            "cartao_ativo": cartao_ativo,
            "mes_atual": f"{mes:02d}",
            "bancos_disponiveis": BANCOS_DISPONIVEIS,
            "active_tab": "cartoes"
        }
    )'''

subst_context_cartoes = '''    cur.execute("SELECT DISTINCT categoria FROM transacoes WHERE tipo = 'despesa' AND categoria IS NOT NULL ORDER BY categoria ASC")
    cats_desp_cartao = [r[0] for r in cur.fetchall() if r[0]]
    if not cats_desp_cartao:
        cats_desp_cartao = list(CATEGORIAS_SUBCATEGORIAS.keys())

    return templates.TemplateResponse(
        request=request,
        name="cartoes.html",
        context={
            "cartoes": cartoes_dados,
            "cartao_ativo": cartao_ativo,
            "mes_atual": f"{mes:02d}",
            "bancos_disponiveis": BANCOS_DISPONIVEIS,
            "categorias_despesa": cats_desp_cartao,
            "categorias_subcategorias": CATEGORIAS_SUBCATEGORIAS,
            "responsaveis": ["Carlos", "Fernanda", "Aparecida", "Outro"],
            "hoje": date.today().strftime("%Y-%m-%d"),
            "active_tab": "cartoes"
        }
    )'''

if alvo_context_cartoes in content:
    content = content.replace(alvo_context_cartoes, subst_context_cartoes, 1)
    print("Sucesso: pagina_cartoes context atualizado!")
else:
    print("Aviso: alvo_context_cartoes não encontrado exatamente.")

# 3. Atualizar api_criar_lancamento para aceitar parcelas, fatura_destino, responsavel e tratar compras em cartoes
alvo_sig_lanc = '''async def api_criar_lancamento(
    data: str = Form(...),
    tipo: str = Form(...),
    valor: Any = Form(...),
    descricao: str = Form(...),
    categoria: str = Form(...),
    subcategoria: Optional[str] = Form(""),
    conta: str = Form(...),
    pago: Optional[int] = Form(0),
    id: Optional[int] = Form(None),
    juros: Optional[Any] = Form(0.0),
    desconto: Optional[Any] = Form(0.0),
    motivo_ajuste: Optional[str] = Form(""),
    escopo_edicao: Optional[str] = Form("somente_esta")
):'''

subst_sig_lanc = '''async def api_criar_lancamento(
    data: str = Form(...),
    tipo: str = Form(...),
    valor: Any = Form(...),
    descricao: str = Form(...),
    categoria: str = Form(...),
    subcategoria: Optional[str] = Form(""),
    conta: str = Form(...),
    pago: Optional[int] = Form(0),
    id: Optional[int] = Form(None),
    juros: Optional[Any] = Form(0.0),
    desconto: Optional[Any] = Form(0.0),
    motivo_ajuste: Optional[str] = Form(""),
    escopo_edicao: Optional[str] = Form("somente_esta"),
    parcelas: Optional[int] = Form(1),
    fatura_destino: Optional[str] = Form("atual"),
    responsavel: Optional[str] = Form(None)
):'''

if alvo_sig_lanc in content:
    content = content.replace(alvo_sig_lanc, subst_sig_lanc, 1)
    print("Sucesso: assinatura api_criar_lancamento atualizada!")
else:
    print("Aviso: alvo_sig_lanc não encontrado.")

# Inserir checagem de cartão em api_criar_lancamento para inserção nova
alvo_insert_lanc = '''        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, juros, desconto, motivo_ajuste)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (str(data)[:10], descricao.strip(), valor_num, tipo, categoria, subcat_str, conta_nome, conta_id, pago_int, afeta_saldo, juros_num, desconto_num, motivo_ajuste_str))
        conn.commit()'''

subst_insert_lanc = '''        # Se for despesa e a conta selecionada for um cartão de crédito cadastrado
        cur.execute("SELECT id FROM cartoes WHERE id = ? OR LOWER(TRIM(nome)) = LOWER(TRIM(?))", (conta_id, conta_nome))
        row_crd_check = cur.fetchone()
        if tipo.strip().lower() == "despesa" and row_crd_check:
            cid_alvo = row_crd_check["id"] if isinstance(row_crd_check, sqlite3.Row) else row_crd_check[0]
            ok_crd, msg_crd, _ = criar_despesa_cartao(
                conn=conn,
                cartao_id=cid_alvo,
                descricao=descricao,
                valor_total=valor_num,
                data_compra=str(data)[:10],
                categoria=categoria,
                subcategoria=subcat_str,
                responsavel=responsavel,
                parcelas=int(parcelas or 1),
                fatura_destino=fatura_destino or "atual"
            )
            if not ok_crd:
                return JSONResponse(status_code=400, content={"status": "erro", "sucesso": False, "erro": msg_crd})
            res_saldo = saldo_service.calcular_saldo_consolidado(conn)
            return {
                "status": "sucesso",
                "sucesso": True,
                "mensagem": msg_crd,
                "saldo_consolidado": float(res_saldo.get("saldo_consolidado", 0.0))
            }

        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, juros, desconto, motivo_ajuste)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (str(data)[:10], descricao.strip(), valor_num, tipo, categoria, subcat_str, conta_nome, conta_id, pago_int, afeta_saldo, juros_num, desconto_num, motivo_ajuste_str))
        conn.commit()'''

if alvo_insert_lanc in content:
    content = content.replace(alvo_insert_lanc, subst_insert_lanc, 1)
    print("Sucesso: tratamento de cartão em api_criar_lancamento adicionado!")
else:
    print("Aviso: alvo_insert_lanc não encontrado.")

# 4. Atualizar api_opcoes_transacao_global para incluir campos completos dos cartões
alvo_opcoes_cartoes = '''        cur.execute("SELECT id, nome, bandeira, limite_total FROM cartoes ORDER BY nome ASC")
        cartoes = [dict(r) for r in cur.fetchall()]'''

subst_opcoes_cartoes = '''        cur.execute("""
            SELECT id, nome, bandeira, limite_total, dia_fechamento, dia_vencimento,
                   COALESCE(titular, 'Carlos') as titular,
                   COALESCE(cor, '#ea580c') as cor,
                   COALESCE(icone, 'carteira.svg') as icone,
                   COALESCE(ultimos_digitos, '0000') as ultimos_digitos
            FROM cartoes
            ORDER BY nome ASC
        """)
        cartoes = [dict(r) for r in cur.fetchall()]'''

if alvo_opcoes_cartoes in content:
    content = content.replace(alvo_opcoes_cartoes, subst_opcoes_cartoes, 1)
    print("Sucesso: api_opcoes_transacao_global enriquecida com detalhes de cartões!")
else:
    print("Aviso: alvo_opcoes_cartoes não encontrado.")

with open("web_app.py", "w", encoding="utf-8") as f:
    f.write(content)
print("web_app.py gravado com sucesso!")

