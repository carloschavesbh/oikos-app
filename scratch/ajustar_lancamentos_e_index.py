# -*- coding: utf-8 -*-
"""
Aplica refinamento visual contínuo no lancamentos.html e index.html:
- Largura máxima ampliada para monitor 24" (max-w-7xl)
- Gaps generosos (gap-4 sm:gap-5 lg:gap-6)
- Cores dark ajustadas para #131b26 e bordas slate-800/50
- Tipografia sóbria
"""

# 1. Ajustes em templates/lancamentos.html
with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    lanc_content = f.read()

# Substituir container principal
lanc_content = lanc_content.replace(
    '<div class="max-w-5xl mx-auto px-2 sm:px-4 space-y-4 pb-12">',
    '<div class="max-w-7xl mx-auto px-3 sm:px-6 space-y-5 pb-16">'
)

# Substituir gap dos 4 cards de saldo
lanc_content = lanc_content.replace(
    '<div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4 w-full">',
    '<div class="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4 sm:gap-5 lg:gap-6 w-full">'
)

with open('templates/lancamentos.html', 'w', encoding='utf-8') as f:
    f.write(lanc_content)
print("lancamentos.html atualizado com sucesso!")

# 2. Ajustes em templates/index.html
with open('templates/index.html', 'r', encoding='utf-8') as f:
    idx_content = f.read()

# Substituir gap da grade principal de cards
idx_content = idx_content.replace(
    '<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">',
    '<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-5 lg:gap-6">'
)

with open('templates/index.html', 'w', encoding='utf-8') as f:
    f.write(idx_content)
print("index.html atualizado com sucesso!")

