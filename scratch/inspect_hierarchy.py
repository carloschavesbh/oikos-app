import re

with open("scratch/cartoes_rendered.html", "r", encoding="utf-8") as f:
    text = f.read()

idx = text.find('id="cartao-bloco-40"')
print("Posição cartao-bloco-40:", idx)
# Mostrar tags de abertura anteriores
tags_anteriores = re.findall(r'<([a-z0-9]+)(\s+[^>]*)?>', text[:idx])
for t in tags_anteriores[-10:]:
    print(t)
