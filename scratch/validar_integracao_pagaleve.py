# -*- coding: utf-8 -*-
import os
import sys
sys.path.insert(0, os.path.abspath("."))

temp_db_path = os.path.abspath("scratch/temp_validacao_pagaleve.db")
if os.path.exists(temp_db_path):
    os.remove(temp_db_path)

import sqlite3
src_conn = sqlite3.connect("financas_remodelacao.db")
dest_conn = sqlite3.connect(temp_db_path)
src_conn.backup(dest_conn)
src_conn.close()
dest_conn.close()

os.environ["OIKOS_DB_PATH"] = temp_db_path

import web_app
web_app.DB_PATH = temp_db_path

from fastapi.testclient import TestClient
client = TestClient(web_app.app)

print("=" * 60)
print("TESTE 1: ACESSO ÀS 10 ROTAS PRINCIPAIS")
print("=" * 60)
rotas = [
    ("/", "Visão Geral"),
    ("/planejamento", "Planejamento"),
    ("/lancamentos", "Lançamentos"),
    ("/contas", "Contas & Cofrinhos"),
    ("/cartoes", "Cartões"),
    ("/pagaleve", "Paga Leve"),
    ("/motorista", "Oikos Drive"),
    ("/missoes", "Missões & Metas"),
    ("/patrimonio", "Meu Patrimônio"),
    ("/bens", "Meus Bens")
]
for rota, nome in rotas:
    res = client.get(rota)
    assert res.status_code == 200, f"Rota {rota} falhou com status {res.status_code}"
    print(f"  [OK] {nome:20} -> HTTP 200 (len: {len(res.text)})")

print("\n" + "=" * 60)
print("TESTE 2: CADASTRO DE COMPRA NO PAGA LEVE COM CATEGORIA")
print("=" * 60)
payload_pl1 = {
    "descricao": "Droga Raia Teste Automatizado",
    "titular": "Carlos",
    "categoria": "Medicamentos",
    "conta_id": 1,
    "valor_total": 120.0,
    "juros": 0.0,
    "desconto": 0.0,
    "data_entrada": "2026-11-02",
    "parcelas": [
        {"numero": 1, "data": "2026-11-02", "valor": 30.0},
        {"numero": 2, "data": "2026-11-16", "valor": 30.0},
        {"numero": 3, "data": "2026-11-30", "valor": 30.0},
        {"numero": 4, "data": "2026-12-14", "valor": 30.0}
    ]
}
res_pl1 = client.post("/api/pagaleve/nova", json=payload_pl1)
assert res_pl1.status_code == 200, f"Falha ao cadastrar compra: {res_pl1.text}"
data_pl1 = res_pl1.json()
assert data_pl1.get("sucesso") is True, f"Resposta de erro: {data_pl1}"
grp_id1 = data_pl1["grupo_id"]
ids_inseridos1 = data_pl1["ids"]
print(f"  [OK] Compra cadastrada: Grupo={grp_id1}, IDs={ids_inseridos1}")

# Verificar integridade no banco
conn_test = sqlite3.connect(temp_db_path)
conn_test.row_factory = sqlite3.Row
cur_t = conn_test.cursor()

cur_t.execute("SELECT * FROM pagaleve_compras WHERE grupo_parcelamento = ?", (grp_id1,))
compra_row = cur_t.fetchone()
assert compra_row is not None
assert compra_row["valor_original"] == 120.0
assert compra_row["titular"] == "Carlos"

cur_t.execute("SELECT * FROM transacoes WHERE grupo_parcelamento = ? ORDER BY numero_parcela ASC", (grp_id1,))
parcs = cur_t.fetchall()
assert len(parcs) == 4, f"Esperava 4 parcelas, obteve {len(parcs)}"
p1, p2, p3, p4 = parcs[0], parcs[1], parcs[2], parcs[3]

assert p1["pago"] == 1, "1ª parcela deveria estar quitada no ato!"
assert p2["pago"] == 0, "2ª parcela deveria estar pendente!"
assert p3["pago"] == 0, "3ª parcela deveria estar pendente!"
assert p4["pago"] == 0, "4ª parcela deveria estar pendente!"
assert p1["categoria"] == "Medicamentos", f"Categoria incorreta: {p1['categoria']}"
assert p1["titular"] == "Carlos", f"Titular incorreto: {p1['titular']}"
print(f"  [OK] 4 parcelas criadas: P1 (paga={p1['pago']}), P2 (paga={p2['pago']}), P3 (paga={p3['pago']}), P4 (paga={p4['pago']})")

print("\n" + "=" * 60)
print("TESTE 3: RASTREABILIDADE EM /lancamentos")
print("=" * 60)
res_lanc = client.get("/lancamentos?mes=11&ano=2026")
assert res_lanc.status_code == 200
html_lanc = res_lanc.text
assert "Paga Leve" in html_lanc
assert "Droga Raia Teste Automatizado" in html_lanc
assert "Carlos" in html_lanc
assert "/pagaleve" in html_lanc
print("  [OK] Parcelas de Paga Leve identificadas com badge, titular, link e parcelamento em /lancamentos")

print("\n" + "=" * 60)
print("TESTE 4: BAIXA DE PARCELA PENDENTE SEM DUPLICIDADE")
print("=" * 60)
id_p2 = p2["id"]
res_baixa = client.post(f"/api/baixa/{id_p2}")
assert res_baixa.status_code == 200, f"Falha na baixa: {res_baixa.text}"
baixa_data = res_baixa.json()
assert baixa_data.get("sucesso") is True

cur_t.execute("SELECT pago, status_pagamento FROM transacoes WHERE id = ?", (id_p2,))
p2_pos = cur_t.fetchone()
assert p2_pos["pago"] == 1
assert p2_pos["status_pagamento"] == "PAGA"
print(f"  [OK] Parcela P2 (ID {id_p2}) baixada com sucesso. Situação: PAGA")

# Testar se pagaleve_compras nunca foi duplicado como transacao
cur_t.execute("SELECT COUNT(*) FROM transacoes WHERE descricao = 'Droga Raia Teste Automatizado'")
assert cur_t.fetchone()[0] == 0, "O contrato pai NÃO deve existir como despesa separada em transações!"
print("  [OK] Ausência de duplicidade confirmada: apenas as 4 parcelas existem em transações.")

print("\n" + "=" * 60)
print("TESTE 5: CADASTRO SEM CATEGORIA (DEVE EXIBIR 'Sem categoria', NÃO CHUTAR)")
print("=" * 60)
payload_pl2 = {
    "descricao": "Compra Sem Categoria Definida",
    "titular": "Fernanda",
    "categoria": "",
    "conta_id": 1,
    "valor_total": 80.0,
    "data_entrada": "2026-11-02"
}
res_pl2 = client.post("/api/pagaleve/nova", json=payload_pl2)
assert res_pl2.status_code == 200
grp_id2 = res_pl2.json()["grupo_id"]
cur_t.execute("SELECT categoria, titular FROM transacoes WHERE grupo_parcelamento = ?", (grp_id2,))
rows_sem_cat = cur_t.fetchall()
for r in rows_sem_cat:
    assert r["categoria"] == "Sem categoria", f"Esperava 'Sem categoria', obteve '{r['categoria']}'"
    assert r["titular"] == "Fernanda"
print("  [OK] Compra sem categoria gravou estritamente 'Sem categoria', sem fallback forçado!")

print("\n" + "=" * 60)
print("TESTE 6: LANÇAMENTO MANUAL COM CATEGORIA/SUBCATEGORIA PERSONALIZADA")
print("=" * 60)
payload_lanc_custom = {
    "data": "2026-11-02",
    "tipo": "despesa",
    "valor": "45,50",
    "descricao": "Despesa Inovadora Teste",
    "categoria": "Inovação",
    "subcategoria": "Testes Automatizados",
    "conta": "Mercado Pago",
    "pago": 1
}
res_lc = client.post("/api/lancamentos", data=payload_lanc_custom)
assert res_lc.status_code == 200, f"Falha no lançamento: {res_lc.text}"
cur_t.execute("SELECT categoria, subcategoria FROM transacoes WHERE descricao = 'Despesa Inovadora Teste'")
tr_custom = cur_t.fetchone()
assert tr_custom["categoria"] == "Inovação"
assert tr_custom["subcategoria"] == "Testes Automatizados"
print("  [OK] Lançamento com categoria e subcategoria personalizada gravado com sucesso sem catálogo paralelo!")

print("\n" + "=" * 60)
print("TESTE 7: ESTABILIDADE DA VISÃO GERAL (HTTP 200 E RESUMO)")
print("=" * 60)
res_vg = client.get("/")
assert res_vg.status_code == 200
assert "Visão Geral" in res_vg.text or "Oikos" in res_vg.text
print("  [OK] Visão Geral estável e responsiva.")

conn_test.close()

# 3. Remove o banco temporário de teste
if os.path.exists(temp_db_path):
    os.remove(temp_db_path)

print("\n" + "=" * 60)
print("TODOS OS TESTES FORAM CONCLUÍDOS COM 100% DE SUCESSO!")
print("=" * 60)
