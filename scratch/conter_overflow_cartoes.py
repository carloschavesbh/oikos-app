with open("templates/cartoes.html", "r", encoding="utf-8") as f:
    text = f.read()

# 1. Container raiz da página
text = text.replace('<div class="space-y-5">', '<div class="space-y-5 w-full min-w-0 max-w-full overflow-x-hidden">')

# 2. Container da seção do cartão
text = text.replace('<div class="secao-cartao space-y-3.5 {% if cartao_ativo and crd.id != cartao_ativo.id %}hidden{% endif %}" id="cartao-bloco-{{ crd.id }}">',
                    '<div class="secao-cartao space-y-3.5 w-full min-w-0 max-w-full overflow-hidden {% if cartao_ativo and crd.id != cartao_ativo.id %}hidden{% endif %}" id="cartao-bloco-{{ crd.id }}">')

# 3. Grid superior
text = text.replace('<div class="grid grid-cols-1 lg:grid-cols-12 gap-3.5 items-stretch">',
                    '<div class="grid grid-cols-1 lg:grid-cols-12 gap-3.5 items-stretch w-full min-w-0">')

# 4. Container da tabela de lançamentos
text = text.replace('<div class="overflow-x-auto">', '<div class="overflow-x-auto w-full max-w-full">')

with open("templates/cartoes.html", "w", encoding="utf-8") as f:
    f.write(text)
print("templates/cartoes.html ajustado para conter overflow!")

