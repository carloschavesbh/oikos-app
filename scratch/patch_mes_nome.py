path = 'web_app.py'
with open(path, 'r', encoding='utf-8') as f:
    text = f.read()

target = '"nome_mes_ano": nome_mes_ano,'
replacement = '"mes_nome": mes_nome,\n            "nome_mes_ano": nome_mes_ano,'

if target in text:
    text = text.replace(target, replacement, 1)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)
    print("Atualizado com sucesso!")
else:
    print("Target nao encontrado!")

