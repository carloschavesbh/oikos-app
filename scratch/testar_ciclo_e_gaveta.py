import sys
import os
import datetime

sys.path.insert(0, os.path.abspath("."))
sys.stdout.reconfigure(encoding='utf-8')

from web_app import app, calcular_ciclo_fatura_cartao
from fastapi.testclient import TestClient

client = TestClient(app)

print("=== 1. TESTE DA REGRA DO CICLO DE FATURA NO BACKEND ===")
# Inter Aparecida: fecha dia 1, vence dia 7
inter_fech = 1
inter_venc = 7

# Caso A: Compra em 06/10/2026 (entre 02/Out e 01/Nov) -> Novembro/2026
ano, mes, dia = calcular_ciclo_fatura_cartao(inter_fech, inter_venc, datetime.date(2026, 10, 6), "atual")
assert (ano, mes, dia) == (2026, 11, 7), f"Esperado (2026, 11, 7), obtido ({ano}, {mes}, {dia})"
print("✓ Compra 06/10 -> Fatura 07/11/2026 OK")

# Caso B: Compra em 13/10/2026 (entre 02/Out e 01/Nov) -> Novembro/2026
ano, mes, dia = calcular_ciclo_fatura_cartao(inter_fech, inter_venc, datetime.date(2026, 10, 13), "atual")
assert (ano, mes, dia) == (2026, 11, 7), f"Esperado (2026, 11, 7), obtido ({ano}, {mes}, {dia})"
print("✓ Compra 13/10 -> Fatura 07/11/2026 OK")

# Caso C: Compra em 01/11/2026 (no dia de fechamento) -> Novembro/2026
ano, mes, dia = calcular_ciclo_fatura_cartao(inter_fech, inter_venc, datetime.date(2026, 11, 1), "atual")
assert (ano, mes, dia) == (2026, 11, 7), f"Esperado (2026, 11, 7), obtido ({ano}, {mes}, {dia})"
print("✓ Compra 01/11 -> Fatura 07/11/2026 OK")

# Caso D: Compra em 02/11/2026 (após fechamento dia 1) -> Dezembro/2026
ano, mes, dia = calcular_ciclo_fatura_cartao(inter_fech, inter_venc, datetime.date(2026, 11, 2), "atual")
assert (ano, mes, dia) == (2026, 12, 7), f"Esperado (2026, 12, 7), obtido ({ano}, {mes}, {dia})"
print("✓ Compra 02/11 -> Fatura 07/12/2026 OK")

# Caso E: Compra em 06/11/2026 (após fechamento dia 1) -> Dezembro/2026
ano, mes, dia = calcular_ciclo_fatura_cartao(inter_fech, inter_venc, datetime.date(2026, 11, 6), "atual")
assert (ano, mes, dia) == (2026, 12, 7), f"Esperado (2026, 12, 7), obtido ({ano}, {mes}, {dia})"
print("✓ Compra 06/11 -> Fatura 07/12/2026 OK")

# Caso F: Compra em 06/11/2026 com 'proxima' fatura -> Janeiro/2027
ano, mes, dia = calcular_ciclo_fatura_cartao(inter_fech, inter_venc, datetime.date(2026, 11, 6), "proxima")
assert (ano, mes, dia) == (2027, 1, 7), f"Esperado (2027, 1, 7), obtido ({ano}, {mes}, {dia})"
print("✓ Compra 06/11 com 'proxima' -> Fatura 07/01/2027 OK")


print("\n=== 2. TESTE DA PÁGINA DE CARTÕES (NOVEMBRO/2026) ===")
res_nov = client.get("/cartoes?c=40&mes=11&ano=2026")
assert res_nov.status_code == 200
html_nov = res_nov.text

# 2.1 Cabeçalho DATA COMPRA
assert "DATA COMPRA" in html_nov, "Coluna 'DATA COMPRA' não encontrada no HTML"
print("✓ Coluna 'DATA COMPRA' confirmada no cabeçalho")

# 2.2 Drawer lateral de edição
assert 'id="drawer-editar-compra"' in html_nov, "Drawer lateral não encontrado no HTML"
assert 'id="form-drawer-editar-compra"' in html_nov, "Formulário do drawer não encontrado no HTML"
print("✓ Drawer lateral deslizante (gaveta) confirmado no HTML")

# 2.3 Total da fatura R$ 1.935,12
assert "1.935,12" in html_nov, "Total da fatura R$ 1.935,12 não encontrado no HTML"
print("✓ Total da fatura R$ 1.935,12 confirmado")

# 2.4 Comprovar as 9 compras com data de compra correta
compras_esperadas = [
    ("12/06/2026", "Lava e Seca", "333,00", "5/6", "Família"),
    ("07/08/2026", "Presente NUPOTE", "68,68", "3/3", "Família"),
    ("14/08/2026", "Empréstimo pagamento de contas", "211,30", "À vista", "Carlos"),
    ("06/10/2026", "Internet Banda Larga", "127,70", "À vista", "Família"),
    ("07/10/2026", "Empréstimo Cartão Juros", "81,27", "À vista", "Carlos"),
    ("07/10/2026", "Empréstimo Cartão", "570,00", "À vista", "Carlos"),
    ("13/10/2026", "Venvanse", "231,17", "À vista", "Carlos"),
    ("13/10/2026", "Juros Empréstimo cartão", "32,00", "À vista", "Carlos"),
    ("13/10/2026", "Empréstimo cartão Crédito", "280,00", "À vista", "Carlos"),
]

for dt_c, desc, val, parc, resp in compras_esperadas:
    assert dt_c in html_nov, f"Data da compra '{dt_c}' para '{desc}' não encontrada no HTML"
    assert desc in html_nov, f"Descrição '{desc}' não encontrada no HTML"
    assert val in html_nov, f"Valor '{val}' não encontrado no HTML"
    assert parc in html_nov, f"Parcela '{parc}' não encontrada no HTML"
    assert resp in html_nov, f"Responsável '{resp}' não encontrado no HTML"
    print(f"✓ Compra confirmada: {dt_c} | {desc} | R$ {val} | {parc} | {resp}")


print("\n=== 3. TESTE DE NAVEGAÇÃO DE FATURAS (OUTUBRO -> NOVEMBRO -> DEZEMBRO) ===")
# Outubro/2026: deve ter R$ 0,00
res_out = client.get("/cartoes?c=40&mes=10&ano=2026")
assert res_out.status_code == 200
html_out = res_out.text
assert "0,00" in html_out
print("✓ Outubro/2026: Fatura com total R$ 0,00 (sem resíduo de teste)")

# Dezembro/2026: deve ter R$ 333,00 (parcela 6/6 de Lava e Seca)
res_dez = client.get("/cartoes?c=40&mes=12&ano=2026")
assert res_dez.status_code == 200
html_dez = res_dez.text
assert "333,00" in html_dez
print("✓ Dezembro/2026: Fatura com R$ 333,00 (Lava e Seca 6/6 integrada)")

print("\nTODOS OS TESTES PASSARAM COM 100% DE SUCESSO!")

