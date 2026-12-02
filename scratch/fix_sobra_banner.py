# -*- coding: utf-8 -*-
with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Normalizar
text_norm = text.replace('\r\n', '\n')

idx1 = text_norm.find('</p>\n        <p class="text-[11px]')
idx2 = text_norm.find('<!-- MINI CARDS RESUMO DO MÊS', idx1)

if idx1 != -1 and idx2 != -1:
    text_norm = text_norm[:idx1] + text_norm[idx2:]
    with open('templates/lancamentos.html', 'w', encoding='utf-8') as f:
        f.write(text_norm)
    print("Sobra do banner removida com sucesso!")
else:
    print(f"Indices: idx1={idx1}, idx2={idx2}")

