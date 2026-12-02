import requests

base_url = "http://127.0.0.1:8000"
r = requests.get(f"{base_url}/cartoes")
assert r.status_code == 200, f"Erro /cartoes: {r.status_code}"
html = r.text

print(f"Status /cartoes: {r.status_code}")

# 1. Checar abrirEdicaoCompraCartao
assert "abrirEdicaoCompraCartao(" in html, "abrirEdicaoCompraCartao nao encontrado no HTML!"
print("OK: abrirEdicaoCompraCartao está no HTML")

# 2. Checar COMPRAS_FATURA_MAP
assert "const COMPRAS_FATURA_MAP =" in html, "COMPRAS_FATURA_MAP nao encontrado!"
print("OK: COMPRAS_FATURA_MAP presente no JS")

# 3. Checar Badge Fixo com SVG
assert "title=\"Despesa Recorrente Fixa\"" in html, "Badge Fixo com SVG nao encontrada!"
print("OK: Badge Fixo com SVG presente")

# 4. Checar Botão Pagar Fatura h-8
assert "h-8 px-3 text-xs font-semibold rounded-md bg-emerald-600" in html, "Botao Pagar Fatura h-8 nao encontrado!"
print("OK: Botão Pagar Fatura h-8 compacto presente")

# 5. Checar Harmonização Gastos por Categoria
assert "text-xs font-semibold uppercase tracking-wider text-slate-500 dark:text-slate-400 flex items-center gap-1.5" in html, "Header Gastos por Categoria nao harmonizado!"
print("OK: Header Gastos por Categoria harmonizado (text-xs font-semibold)")

assert "text-xs font-semibold text-slate-500 dark:text-slate-400 shrink-0" in html, "Porcentagem nao harmonizada!"
print("OK: Porcentagem harmonizada com nome da categoria (text-xs font-semibold)")

print("TODAS AS VALIDAÇÕES AUTOMATIZADAS PASSARAM COM SUCESSO!")

