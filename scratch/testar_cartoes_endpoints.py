import urllib.request
import re

# 1. Testar acesso padrão (deve abrir em Dezembro/2026)
req1 = urllib.request.urlopen('http://127.0.0.1:8000/cartoes')
html1 = req1.read().decode('utf-8')

print('Status default /cartoes:', req1.status)
# Verificar se abriu em Dezembro 2026
assert 'Dezembro 2026' in html1, 'Deveria abrir por padrão em Dezembro 2026'
assert 'Meus Cartões' in html1, 'Deveria ter título Meus Cartões'
assert '+ Despesa no Cartão' not in html1, 'Não deveria ter botão de cabeçalho + Despesa no Cartão'
assert 'Gastos por Categoria' in html1, 'Deveria ter Donut Chart Gastos por Categoria'
assert 'Academia / Wellhub' in html1, 'Deveria listar categorias da fatura de Dezembro'
print('TEST 1 OK: /cartoes abriu por padrão em Dezembro 2026 com Donut Chart de Categorias!')

# 2. Testar acesso retroativo a Novembro 2026
req2 = urllib.request.urlopen('http://127.0.0.1:8000/cartoes?mes=11&ano=2026')
html2 = req2.read().decode('utf-8')

print('Status /cartoes?mes=11&ano=2026:', req2.status)
assert 'Novembro 2026' in html2, 'Deveria abrir em Novembro 2026'
# Verificar se não há mais dois checks sobrepostos ("✓ ✓")
assert '✓ ✓' not in html2, 'Não deveria ter dois checks sobrepostos'
# Verificar se a coluna Status foi removida
assert '<th class="py-2.5 px-4 text-right whitespace-nowrap">Valor</th>\n                <th class="py-2.5 px-3 text-center w-8">⋯</th>' in html2, 'Coluna Status deveria ter sido removida'
print('TEST 2 OK: /cartoes?mes=11&ano=2026 exibe Novembro 2026 sem coluna Status e sem dois checks sobrepostos!')
print('ALL TESTS PASSED!')
