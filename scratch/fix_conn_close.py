with open("web_app.py", "r", encoding="utf-8") as f:
    text = f.read()

target = """    conn.close()

    cur.execute("SELECT DISTINCT categoria FROM transacoes WHERE tipo = 'despesa' AND categoria IS NOT NULL ORDER BY categoria ASC")
    cats_desp_cartao = [r[0] for r in cur.fetchall() if r[0]]
    if not cats_desp_cartao:
        cats_desp_cartao = list(CATEGORIAS_SUBCATEGORIAS.keys())"""

replacement = """    cur.execute("SELECT DISTINCT categoria FROM transacoes WHERE tipo = 'despesa' AND categoria IS NOT NULL ORDER BY categoria ASC")
    cats_desp_cartao = [r[0] for r in cur.fetchall() if r[0]]
    if not cats_desp_cartao:
        cats_desp_cartao = list(CATEGORIAS_SUBCATEGORIAS.keys())

    conn.close()"""

if target in text:
    text = text.replace(target, replacement, 1)
    with open("web_app.py", "w", encoding="utf-8") as f:
        f.write(text)
    print("Sucesso!")
else:
    print("Alvo não encontrado, verificando normalização...")
    text_norm = text.replace("\r\n", "\n")
    if target in text_norm:
        text_norm = text_norm.replace(target, replacement, 1)
        with open("web_app.py", "w", encoding="utf-8") as f:
            f.write(text_norm)
        print("Sucesso com normalizacao!")
    else:
        print("Ainda não encontrado!")

