with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

# Remove a ocorrência solta
text = text.replace('@app.post("/motorista/abastecer")\n\n@app.post("/api/drive/abastecimentos/{abastecimento_id}")', '@app.post("/api/drive/abastecimentos/{abastecimento_id}")')
text = text.replace('@app.post("/motorista/abastecer")\r\n\r\n@app.post("/api/drive/abastecimentos/{abastecimento_id}")', '@app.post("/api/drive/abastecimentos/{abastecimento_id}")')

if '@app.post("/motorista/abastecer")' not in text:
    text = text.replace('@app.post("/api/abastecer")\nasync def api_motorista_abastecer', '@app.post("/motorista/abastecer")\n@app.post("/api/abastecer")\nasync def api_motorista_abastecer')
    text = text.replace('@app.post("/api/abastecer")\r\nasync def api_motorista_abastecer', '@app.post("/motorista/abastecer")\r\n@app.post("/api/abastecer")\r\nasync def api_motorista_abastecer')

with open('web_app.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Decorators corrigidos com sucesso!")

