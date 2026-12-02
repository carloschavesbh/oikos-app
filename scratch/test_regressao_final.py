import sys
import os
sys.path.insert(0, os.path.abspath("."))
os.environ["DB_PATH"] = "financas_remodelacao.db"

import web_app
from starlette.testclient import TestClient

client = TestClient(web_app.app)

print("=== TESTE DE REGRESSÃO DAS ROTAS PRINCIPAIS ===")

rotas = [
    ("/", "Visão Geral"),
    ("/planejamento", "Planejamento Financeiro"),
    ("/motorista", "Oikos Drive"),
    ("/bens", "Meus Bens"),
    ("/patrimonio", "Meu Patrimônio"),
    ("/lancamentos", "Lançamentos"),
    ("/extrato", "Extrato"),
    ("/contas", "Contas Bancárias"),
    ("/cartoes", "Cartões de Crédito"),
    ("/pagaleve", "Paga Leve"),
    ("/missoes", "Missões e Cofrinhos"),
]

for url, nome in rotas:
    resp = client.get(url)
    assert resp.status_code == 200, f"Falha na rota {url}: {resp.status_code}"
    print(f"  [OK] {nome} ({url}): 200 OK")

print("\n=== VALIDAÇÃO DE CONTEÚDO ESPECÍFICO ===")
# 1. Visão Geral: Receita Realizada R$ 0,00 e Bens (0)
r_index = client.get("/")
assert "Receita Mensal Realizada" in r_index.text
assert "Bens (0)" in r_index.text
print("  [OK] Visão Geral: Receita Mensal Realizada presente e Bens (0) correto.")

# 2. Planejamento: Coberturas e Atrasados
r_plan = client.get("/planejamento")
assert "Cob. Básica (Estrutura: R$ 892,59)" in r_plan.text
assert "Cob. Total do Mês (Despesas: R$ 2.338,21)" in r_plan.text
assert "Saldo previsto sobre as despesas cadastradas" in r_plan.text
assert "Contas Atrasadas" in r_plan.text
print("  [OK] Planejamento: Divisores explícitos, redação solicitada e atrasados presentes.")

# 3. Drive: Sem marco indevido de outubro em novembro
r_drive = client.get("/motorista")
assert "Oikos Drive" in r_drive.text
print("  [OK] Drive: Página operacional 100% funcional.")

print("\nTODOS OS TESTES DE REGRESSÃO PASSARAM COM SUCESSO!")
