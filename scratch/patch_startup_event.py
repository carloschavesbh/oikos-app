with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

target = 'templates.env.globals["OIKOS_EDICAO_NOME"] = OIKOS_EDICAO_NOME\n\n\n@app.get("/manifest.json", include_in_schema=False)'
replacement = '''templates.env.globals["OIKOS_EDICAO_NOME"] = OIKOS_EDICAO_NOME


@app.on_event("startup")
async def startup_event():
    try:
        conn = conectar_db()
        conn.close()
    except Exception as e:
        print(f"Aviso no startup ao inicializar banco: {e}")


@app.get("/manifest.json", include_in_schema=False)'''

# Normalize newlines for replacement
if '\r\n' in text:
    target_crlf = target.replace('\n', '\r\n')
    replacement_crlf = replacement.replace('\n', '\r\n')
    assert target_crlf in text, "target_crlf not in text"
    new_text = text.replace(target_crlf, replacement_crlf, 1)
else:
    assert target in text, "target not in text"
    new_text = text.replace(target, replacement, 1)

with open('web_app.py', 'w', encoding='utf-8') as f:
    f.write(new_text)

print("startup_event adicionado com sucesso!")

