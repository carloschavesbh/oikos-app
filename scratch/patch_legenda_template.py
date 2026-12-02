path = "templates/cartoes.html"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

target = "<span>Fatura de {{ mes_nome }}/{{ ano_selecionado }}</span>"
replacement = "<span>Fatura de {{ nome_mes_ano.split(' ')[0] }}/{{ ano_selecionado }}</span>"

if target in text:
    text = text.replace(target, replacement, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print("Sucesso ao atualizar legenda no template!")
else:
    print("Target nao encontrado!")

