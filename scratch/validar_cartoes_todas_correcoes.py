import requests
import json

base_url = "http://127.0.0.1:8000"

# 1. Testar GET /cartoes
r = requests.get(f"{base_url}/cartoes")
assert r.status_code == 200, f"Erro status /cartoes: {r.status_code}"
html = r.text

print(f"Status /cartoes: {r.status_code}")

# Verificar contagem de WellHub Júnior
wellhub_count = html.count("WellHub Júnior")
print(f"Ocorrências de 'WellHub Júnior' no HTML: {wellhub_count}")

# Verificar badge Fixo
has_badge_fixo = '>Fixo</span>' in html
print(f"Possui badge '>Fixo</span>': {has_badge_fixo}")

# Verificar legenda "Fatura de Dezembro/2026"
has_legenda_dezembro = "Fatura de Dezembro/2026" in html
print(f"Possui legenda 'Fatura de Dezembro/2026': {has_legenda_dezembro}")

# Verificar botão Pagar Fatura compacto
has_botao_compacto = "h-9 px-3.5 py-1.5 text-sm font-semibold rounded-lg bg-emerald-600" in html
print(f"Possui botão compacto 'h-9': {has_botao_compacto}")

# Verificar gradiente com cor
has_gradient = "linear-gradient(135deg, #ff7a00" in html or "from-[" in html or "background: linear-gradient" in html
print(f"Possui gradiente configurado: {has_gradient}")

# 2. Testar PUT /api/cartoes/1
payload = {
    "nome": "Cartão Inter Aparecida",
    "limite": 5000.0,
    "dia_fechamento": 1,
    "dia_vencimento": 10,
    "cor": "#ff7a00"
}
r_put = requests.put(f"{base_url}/api/cartoes/1", json=payload)
print(f"Status PUT /api/cartoes/1: {r_put.status_code}, Resp: {r_put.text}")

print("Validações concluídas!")

