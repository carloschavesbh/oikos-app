with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

pos_start = text.find('def formatar_moeda_br(valor: Any) -> str:')
pos_end = text.find('def formatar_numero_br(val, casas: int = 1) -> str:')
print(text[pos_start:pos_end])

