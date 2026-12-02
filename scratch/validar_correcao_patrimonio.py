# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.abspath("."))

temp_db_path = os.path.abspath("scratch/temp_validacao_patrimonio.db")
if os.path.exists(temp_db_path):
    os.remove(temp_db_path)

import sqlite3
src = sqlite3.connect("financas_remodelacao.db")
dst = sqlite3.connect(temp_db_path)
src.backup(dst)
src.close()
dst.close()

os.environ["OIKOS_DB_PATH"] = temp_db_path

import web_app
web_app.DB_PATH = temp_db_path

import patrimonio_service
from fastapi.testclient import TestClient

client = TestClient(web_app.app)
conn_temp = sqlite3.connect(temp_db_path)
conn_temp.row_factory = sqlite3.Row

print("=" * 70)
print("TESTE 1: ACESSO À TELA MEU PATRIMÔNIO (/patrimonio)")
print("=" * 70)
res_pat = client.get("/patrimonio")
assert res_pat.status_code == 200, f"Falha na rota /patrimonio: {res_pat.status_code}"
html_pat = res_pat.text
assert "Meu Patrimônio" in html_pat
assert "Nenhum registro cadastrado nesta área." in html_pat
print("  [OK] /patrimonio retornou HTTP 200 e mensagem padronizada 'Nenhum registro cadastrado nesta área.'")

print("\n" + "=" * 70)
print("TESTE 2: CONTA RECORRENTE FUTURA (CLARO) NÃO REDUZ O PATRIMÔNIO")
print("=" * 70)
resumo = patrimonio_service.obter_resumo_patrimonial(conn_temp)

# Outros parcelamentos deve estar zerado e sem itens da Claro
assert resumo["total_outros_parc"] == 0.0, f"Esperava 0.0, obteve {resumo['total_outros_parc']}"
assert len(resumo["transacoes_outros_parc"]) == 0, f"Lista deveria estar vazia: {resumo['transacoes_outros_parc']}"

# Verifica se os R$ 407,64 deixaram de ser passivo
assert resumo["total_passivos"] == 2441.01, f"Passivo esperado 2441.01, obteve {resumo['total_passivos']}"
assert resumo["patrimonio_liquido"] == 43748.46, f"PL esperado 43748.46, obteve {resumo['patrimonio_liquido']}"
print(f"  [OK] Total de Ativos: R$ {resumo['total_ativos']:.2f}")
print(f"  [OK] Total de Passivos: R$ {resumo['total_passivos']:.2f} (sem os R$ 407,64 da Claro)")
print(f"  [OK] Patrimônio Líquido Corrigido: R$ {resumo['patrimonio_liquido']:.2f}")

print("\n" + "=" * 70)
print("TESTE 3: AS CONTAS RECORRENTES DA CLARO CONTINUAM NO ORÇAMENTO E CALENDÁRIO")
print("=" * 70)
cur = conn_temp.cursor()
cur.execute("SELECT COUNT(*) FROM transacoes WHERE grupo_parcelamento = 'fixa_claro_carlos'")
qtd_claro = cur.fetchone()[0]
assert qtd_claro == 13, f"Esperava 13 registros da Claro no banco, encontrou {qtd_claro}"

# Testa visibilidade em /lancamentos de novembro 2026
res_nov = client.get("/lancamentos?mes=11&ano=2026")
assert res_nov.status_code == 200
assert "Claro Móvel Carlos" in res_nov.text
print("  [OK] As 13 transações da Claro continuam 100% preservadas e ativas no extrato e orçamento mensal!")

print("\n" + "=" * 70)
print("TESTE 4: CONTAS COTIDIANAS ATRASADAS CONTINUAM NAS PENDÊNCIAS SEM VIRAR DÍVIDA PATRIMONIAL")
print("=" * 70)
# Copasa (ID 2541) e CEMIG (ID 2595)
cur.execute("SELECT id, descricao, valor, pago FROM transacoes WHERE id IN (2541, 2595)")
rows_atrasadas = cur.fetchall()
for r in rows_atrasadas:
    assert r["pago"] == 0, f"Conta {r['id']} deveria estar pendente"
# Confere que nenhuma delas foi parar nos passivos patrimoniais
ids_passivos = {it["id"] for it in resumo["transacoes_cartao"] + resumo["transacoes_pagaleve"] + resumo["transacoes_outros_parc"]}
assert 2541 not in ids_passivos
assert 2595 not in ids_passivos
print("  [OK] Contas de água e energia atrasadas continuam nas pendências operacionais sem virar dívida patrimonial.")

print("\n" + "=" * 70)
print("TESTE 5: COMPRA PARCELADA LEGÍTIMA CONTINUA NOS PASSIVOS")
print("=" * 70)
# Insere uma compra parcelada legítima de bem durável (carnê de loja fora de cartão e Paga Leve)
cur.execute("""
    INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, pago, grupo_parcelamento, numero_parcela, total_parcelas_compra)
    VALUES ('2026-12-05', 'Crediário Sofá Retrátil 01/06', 250.00, 'despesa', 'Móveis & Decoração', 'Sala', 'Dinheiro / Carteira', 0, 'carne_sofa', 1, 6)
""")
conn_temp.commit()
tid_carne = cur.lastrowid

resumo_pos_carne = patrimonio_service.obter_resumo_patrimonial(conn_temp)
assert resumo_pos_carne["total_outros_parc"] == 250.00
assert len(resumo_pos_carne["transacoes_outros_parc"]) == 1
assert resumo_pos_carne["transacoes_outros_parc"][0]["id"] == tid_carne
print("  [OK] Compra parcelada legítima de bem durável foi corretamente reconhecida em Outros Parcelamentos!")

print("\n" + "=" * 70)
print("TESTE 6: BAIXA DE PARCELA REDUZ A OBRIGAÇÃO UMA ÚNICA VEZ")
print("=" * 70)
passivo_antes_baixa = resumo_pos_carne["total_passivos"]
res_bx = client.post(f"/api/baixa/{tid_carne}")
assert res_bx.status_code == 200

resumo_pos_baixa = patrimonio_service.obter_resumo_patrimonial(conn_temp)
assert resumo_pos_baixa["total_outros_parc"] == 0.00
assert resumo_pos_baixa["total_passivos"] == round(passivo_antes_baixa - 250.00, 2)
print("  [OK] Baixa da parcela liquidou a obrigação e recalculou o passivo patrimonial com exatidão.")

print("\n" + "=" * 70)
print("TESTE 7: TODAS AS 10 ROTAS PRINCIPAIS CONTINUAM COM HTTP 200")
print("=" * 70)
rotas = ["/", "/planejamento", "/lancamentos", "/contas", "/cartoes", "/pagaleve", "/motorista", "/missoes", "/patrimonio", "/bens"]
for r in rotas:
    res = client.get(r)
    assert res.status_code == 200, f"Rota {r} retornou {res.status_code}"
print("  [OK] 10 rotas retornando HTTP 200 com estabilidade absoluta.")

conn_temp.close()
if os.path.exists(temp_db_path):
    os.remove(temp_db_path)

print("\n" + "=" * 70)
print("TODOS OS 7 TESTES CONCLUÍDOS COM 100% DE SUCESSO!")
print("=" * 70)

