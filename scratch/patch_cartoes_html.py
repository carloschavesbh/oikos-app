with open("templates/cartoes.html", "rb") as f:
    content = f.read()

target = b"{% if item.numero_parcela and item.total_parcelas_compra %}"
replacement = b"{% if item.numero_parcela and item.total_parcelas_compra and item.total_parcelas_compra > 1 %}"

if target in content:
    content = content.replace(target, replacement, 1)
    with open("templates/cartoes.html", "wb") as f:
        f.write(content)
    print("Patch em templates/cartoes.html aplicado com sucesso!")
else:
    print("Target não encontrado em templates/cartoes.html!")

