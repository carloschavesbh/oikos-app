with open("web_app.py", "r", encoding="utf-8") as f:
    code = f.read()

endpoint_opcoes = '''
@app.get("/api/opcoes-transacao-global")
async def api_opcoes_transacao_global():
    """Retorna as opções reais e ativas para alimentar o modal global de transações."""
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, nome, tipo, cor, COALESCE(icone, '🏦') as icone FROM contas_config WHERE id NOT IN (SELECT id FROM contas_config WHERE tipo = 'investimento') ORDER BY nome ASC")
        contas = [dict(r) for r in cur.fetchall()]

        cur.execute("SELECT DISTINCT categoria FROM transacoes WHERE tipo = 'despesa' AND categoria IS NOT NULL ORDER BY categoria ASC")
        cats_desp = [r[0] for r in cur.fetchall() if r[0]]

        cur.execute("SELECT DISTINCT categoria FROM transacoes WHERE tipo = 'receita' AND categoria IS NOT NULL ORDER BY categoria ASC")
        cats_rec = [r[0] for r in cur.fetchall() if r[0]]

        cur.execute("SELECT id, nome, bandeira, limite_total FROM cartoes ORDER BY nome ASC")
        cartoes = [dict(r) for r in cur.fetchall()]

        return {
            "sucesso": True,
            "hoje": date.today().strftime("%Y-%m-%d"),
            "contas": contas,
            "categorias_despesa": cats_desp,
            "categorias_receita": cats_rec,
            "cartoes": cartoes
        }
    finally:
        conn.close()
'''

if "/api/opcoes-transacao-global" not in code:
    code += "\n\n" + endpoint_opcoes.strip() + "\n"
    with open("web_app.py", "w", encoding="utf-8") as f:
        f.write(code)
    print("Endpoint /api/opcoes-transacao-global adicionado com sucesso!")
else:
    print("Endpoint já existe")

