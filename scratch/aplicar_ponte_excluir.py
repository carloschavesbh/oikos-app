with open("web_app.py", "r", encoding="utf-8") as f:
    c = f.read()

target = """        if not target_id:
            raise HTTPException(status_code=400, detail="ID da conta não informado.")"""

replacement = """        if not target_id:
            # Se for exclusão de transação/conta a pagar enviada para /contas/excluir
            tem_transacao = False
            if "application/json" in content_type and payload.get("transacao_id"):
                tem_transacao = True
            elif "form" in content_type and form.get("transacao_id"):
                tem_transacao = True
            if tem_transacao:
                conn.close()
                return await api_excluir_conta(request)
            raise HTTPException(status_code=400, detail="ID da conta não informado.")"""

if target in c:
    c = c.replace(target, replacement, 1)
    with open("web_app.py", "w", encoding="utf-8") as f:
        f.write(c)
    print("Atualizado LF!")
else:
    target_crlf = target.replace("\n", "\r\n")
    replacement_crlf = replacement.replace("\n", "\r\n")
    if target_crlf in c:
        c = c.replace(target_crlf, replacement_crlf, 1)
        with open("web_app.py", "w", encoding="utf-8") as f:
            f.write(c)
        print("Atualizado CRLF!")
    else:
        print("Não encontrado")

