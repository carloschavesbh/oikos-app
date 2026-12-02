with open('web_app.py', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if any(k in l for k in ['/excluir', 'delete_transacao', 'excluir_transacao', 'DELETE', '/api/transacoes']):
        print(f"Linha {i+1}: {l.strip()}")

