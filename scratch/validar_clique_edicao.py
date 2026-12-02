import requests

r = requests.get("http://127.0.0.1:8000/cartoes")
assert r.status_code == 200, f"Erro /cartoes: {r.status_code}"
html = r.text

print("Status /cartoes:", r.status_code)

# 1. Checar classes e data-id do TR
assert 'class="cursor-pointer hover:bg-slate-50/50 dark:hover:bg-slate-800/40 transition"' in html, "Classes do TR nao encontradas!"
assert 'data-id="21"' in html, "data-id=21 nao encontrado no TR!"
assert 'onclick="abrirEdicaoCompraCartao(21)"' in html, "onclick abrirEdicaoCompraCartao no TR nao encontrado!"
print("OK: TR possui classes, data-id e onclick abrirEdicaoCompraCartao")

# 2. Checar botão de menu ⋯
assert 'onclick="event.stopPropagation(); abrirEdicaoCompraCartao(21)"' in html, "onclick do botao ⋯ nao encontrado!"
print("OK: Botao ⋯ possui onclick direto abrirEdicaoCompraCartao sem conflito de propagacao")

# 3. Checar window.abrirEdicaoCompraCartao
assert "window.abrirEdicaoCompraCartao = abrirEdicaoCompraCartao;" in html, "window.abrirEdicaoCompraCartao nao exposto no escopo global!"
print("OK: window.abrirEdicaoCompraCartao exposto globalmente")

# 4. Checar chamada a /api/cartoes/compras/${id}
assert "fetch(`/api/cartoes/compras/${id}`)" in html, "fetch da API /api/cartoes/compras/${id} nao encontrado no JS!"
print("OK: fetch /api/cartoes/compras/${id} configurado como fallback")

print("TODAS AS VALIDAÇÕES AUTOMATIZADAS FORAM CONCLUÍDAS COM SUCESSO!")

