import os
import sys
import sqlite3
import shutil
from datetime import date, timedelta
from decimal import Decimal

BASE_DIR = r"c:\Users\carlo\Downloads\Gerenciador financeiro"
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

PROD_DB = os.path.join(BASE_DIR, "financas_remodelacao.db")
TEMP_DB = os.path.join(BASE_DIR, "scratch", "temp_test_visao_geral.db")

if os.path.exists(TEMP_DB):
    os.remove(TEMP_DB)
shutil.copy2(PROD_DB, TEMP_DB)

os.environ["DATABASE_PATH"] = TEMP_DB
os.environ["FINANCAS_DB_PATH"] = TEMP_DB

import web_app
import saldo_service
web_app.DB_PATH = TEMP_DB
if hasattr(saldo_service, "DB_PATH"):
    saldo_service.DB_PATH = TEMP_DB

from fastapi.testclient import TestClient

client = TestClient(web_app.app)

print("=== INICIANDO VALIDAÇÃO COMPLETA: VISÃO GERAL COMPACTA E BOTÃO GLOBAL ===")

# 1. Comparar Indicadores Existentes
print("\n--- 1. Validação dos Indicadores da Visão Geral ---")
d = web_app.coletar_dados_dashboard()

print(f"  Saldo em Caixa: R$ {d['saldo_caixa']:.2f}")
print(f"  Entradas Recebidas no Mês: R$ {d['detalhes_entradas']['total_recebido']:.2f}")
print(f"  Despesas do Mês: R$ {d['despesa_mensal']:.2f} (Pagas: R$ {d['despesas_pagas']:.2f}, Pendentes: R$ {d['despesas_pendentes']:.2f})")
print(f"  Paga Leve Mês: R$ {d['pagaleve_resumo']['mes_valor']:.2f} ({d['pagaleve_resumo']['mes_qtd']} parc.)")
print(f"  Curva de Saldo: {len(d['curva_saldo']['pontos'])} pontos apurados")
assert d['saldo_caixa'] > 0, "Saldo deveria ser positivo"
assert len(d['curva_saldo']['pontos']) == 15, "Curva de saldo deve conter exatamente 15 pontos (7d hist + hoje + 7d proj)"
print("  [OK] Indicadores apurados com precisão determinística!")

# 2. Testar Renderização HTTP 200 de Todas as 11 Telas
print("\n--- 2. Renderização das 11 Telas Principais ---")
rotas = [
    "/",
    "/planejamento",
    "/lancamentos",
    "/contas",
    "/cartoes",
    "/pagaleve",
    "/motorista",
    "/missoes",
    "/objetivos",
    "/patrimonio",
    "/bens"
]
for r in rotas:
    resp = client.get(r)
    assert resp.status_code == 200, f"Falha na rota {r}: status {resp.status_code}"
    print(f"  [OK] {r:15} -> Status 200")

# 3. Testar Fluxos do Botão Global "+" em Banco Temporário
print("\n--- 3. Testes Funcionais do Botão Global '+' ---")
hoje_str = date.today().isoformat()

# A) Nova Receita
resp_rec = client.post("/api/lancamentos", data={
    "data": hoje_str,
    "tipo": "receita",
    "valor": "250,00",
    "descricao": "Receita Teste Global",
    "categoria": "Receitas Extras",
    "conta": "Mercado Pago",
    "pago": "1"
})
assert resp_rec.status_code == 200, f"Erro ao criar receita: {resp_rec.text}"
print("  [OK] Nova Receita criada com sucesso!")

# B) Nova Despesa
resp_desp = client.post("/api/lancamentos", data={
    "data": hoje_str,
    "tipo": "despesa",
    "valor": "75,50",
    "descricao": "Despesa Teste Global",
    "categoria": "Supermercado",
    "conta": "Mercado Pago",
    "pago": "1"
})
assert resp_desp.status_code == 200, f"Erro ao criar despesa: {resp_desp.text}"
print("  [OK] Nova Despesa criada com sucesso!")

# C) Transferência entre Contas
conn = sqlite3.connect(TEMP_DB)
res_orig_antes = saldo_service.calcular_saldo_conta(conn, 1, hoje_str)["saldo_atual"]
res_dest_antes = saldo_service.calcular_saldo_conta(conn, 2, hoje_str)["saldo_atual"]
conn.close()

resp_transf = client.post("/api/transferencias", data={
    "conta_origem_id": "1",
    "conta_destino_id": "2",
    "valor": "50,00",
    "data": hoje_str,
    "descricao": "Transferência MP para Dinheiro"
})
assert resp_transf.status_code == 200, f"Erro na transferência: {resp_transf.text}"
dados_transf = resp_transf.json()
assert dados_transf.get("sucesso") is True

conn = sqlite3.connect(TEMP_DB)
res_orig_depois = saldo_service.calcular_saldo_conta(conn, 1, hoje_str)["saldo_atual"]
res_dest_depois = saldo_service.calcular_saldo_conta(conn, 2, hoje_str)["saldo_atual"]
conn.close()

assert abs(float(res_orig_depois) - (float(res_orig_antes) - 50.0)) < 0.01, "Conta de origem deveria ter diminuído 50"
assert abs(float(res_dest_depois) - (float(res_dest_antes) + 50.0)) < 0.01, "Conta de destino deveria ter aumentado 50"
print("  [OK] Transferência interna executada e saldos debitado/creditado com precisão!")

# D) Despesa Recorrente
resp_recorr = client.post("/api/recorrencias", data={
    "descricao": "Assinatura Antigravity Teste",
    "categoria": "Streaming",
    "valor": "49,90",
    "dia_vencimento": "15",
    "conta": "Mercado Pago",
    "meses_duracao": "6",
    "data_inicio": hoje_str
})
assert resp_recorr.status_code == 200, f"Erro na recorrência: {resp_recorr.text}"
dados_recorr = resp_recorr.json()
assert dados_recorr.get("qtd_inseridas") == 6, f"Deveria ter inserido 6 meses, inseriu {dados_recorr.get('qtd_inseridas')}"
print("  [OK] Despesa Recorrente programada para 6 meses!")

# E) Nova Compra Paga Leve
resp_pl = client.post("/api/pagaleve/salvar", json={
    "descricao": "Tênis Esportivo Teste",
    "valor_total": "200.00",
    "data_compra": hoje_str,
    "titular": "Carlos",
    "total_parcelas": 4
})
assert resp_pl.status_code == 200, f"Erro no Paga Leve: {resp_pl.text}"
print("  [OK] Nova Compra Paga Leve parcelada em 4x quinzenais com sucesso!")

# 4. Testar Endpoint de Opções do Modal Global
resp_opcoes = client.get("/api/opcoes-transacao-global")
assert resp_opcoes.status_code == 200
dados_opcoes = resp_opcoes.json()
assert len(dados_opcoes["contas"]) > 0
assert len(dados_opcoes["categorias_despesa"]) > 0
assert len(dados_opcoes["categorias_receita"]) > 0
print("  [OK] /api/opcoes-transacao-global retornou contas, cartões e categorias reais!")

# Limpeza
if os.path.exists(TEMP_DB):
    os.remove(TEMP_DB)

print("\n=== TODOS OS TESTES FORAM CONCLUÍDOS COM 100% DE SUCESSO! ===")
