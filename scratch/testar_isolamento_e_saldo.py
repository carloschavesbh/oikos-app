import urllib.request
import json
import re

url_base = "http://127.0.0.1:8000"

print("--- TESTE 1: GET /lancamentos?mes=11&ano=2026 ---")
req = urllib.request.Request(f"{url_base}/lancamentos?mes=11&ano=2026")
with urllib.request.urlopen(req) as resp:
    html = resp.read().decode('utf-8')

has_saldo_card = 'id="valor-saldo-atual-disponivel"' in html
m_atrasadas = re.search(r'id="contador-atrasadas">(\d+)<', html)
qtd_atrasadas_html = m_atrasadas.group(1) if m_atrasadas else "NÃO ENCONTRADO"
count_mes_passado = html.count('data-mes-passado="1"')

print(f"Card Saldo Disponível com ID: {has_saldo_card}")
print(f"Contador de Atrasadas no HTML: {qtd_atrasadas_html}")
print(f"Total de linhas com data-mes-passado='1': {count_mes_passado}")

print("\n--- TESTE 2: TOGGLE-STATUS DE TRANSAÇÃO ATRASADA (Copasa id 2541, R$ 72,46) ---")
# 1. Obter saldo antes
m_saldo_antes = re.search(r'id="valor-saldo-atual-disponivel"[^>]*>\s*(R\$\s*[\d\.,]+)', html)
saldo_str_antes = m_saldo_antes.group(1) if m_saldo_antes else "N/A"
print(f"Saldo Consolidado antes: {saldo_str_antes}")

# 2. Toggle para PAGO
req_toggle = urllib.request.Request(
    f"{url_base}/api/lancamentos/2541/toggle-status",
    data=b"{}",
    headers={"Content-Type": "application/json"}
)
with urllib.request.urlopen(req_toggle) as resp:
    res1 = json.loads(resp.read().decode('utf-8'))

print("\nResultado após marcar como PAGO:")
print(f"  Novo status: {res1.get('novo_status')}")
print(f"  Pago: {res1.get('pago')}")
print(f"  Saldo Conta ({res1.get('conta_nome')}): {res1.get('novo_saldo_conta')}")
print(f"  Saldo Atual Disponível: {res1.get('saldo_atual_disponivel')} (num: {res1.get('saldo_atual_disponivel_valor')})")
print(f"  Qtd Atrasadas: {res1.get('qtd_atrasadas')}")

# 3. Toggle de volta para PENDENTE (estornar)
with urllib.request.urlopen(req_toggle) as resp:
    res2 = json.loads(resp.read().decode('utf-8'))

print("\nResultado após estornar para PENDENTE:")
print(f"  Novo status: {res2.get('novo_status')}")
print(f"  Pago: {res2.get('pago')}")
print(f"  Saldo Conta ({res2.get('conta_nome')}): {res2.get('novo_saldo_conta')}")
print(f"  Saldo Atual Disponível: {res2.get('saldo_atual_disponivel')} (num: {res2.get('saldo_atual_disponivel_valor')})")
print(f"  Qtd Atrasadas: {res2.get('qtd_atrasadas')}")

# Validação da diferença
dif_pago = res2.get('saldo_atual_disponivel_valor') - res1.get('saldo_atual_disponivel_valor')
print(f"\nDiferença estornada: R$ {dif_pago:.2f} (Esperado: R$ 72.46)")
assert round(dif_pago, 2) == 72.46, f"Esperado 72.46, obtido {dif_pago}"
assert res1.get('qtd_atrasadas') == 19, f"Esperado 19 atrasadas após baixa, obtido {res1.get('qtd_atrasadas')}"
assert res2.get('qtd_atrasadas') == 20, f"Esperado 20 atrasadas após estorno, obtido {res2.get('qtd_atrasadas')}"
print("\n>>> TODOS OS TESTES PASSARAM COM SUCESSO ABSOLUTO! <<<")

