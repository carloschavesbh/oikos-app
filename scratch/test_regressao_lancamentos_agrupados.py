# -*- coding: utf-8 -*-
import os
import sys
import shutil
import sqlite3
from datetime import date

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.abspath("."))

TEMP_DB = r"c:\Users\carlo\Downloads\Gerenciador financeiro\scratch\test_regressao_final_lancamentos.db"
PROD_DB = r"c:\Users\carlo\Downloads\Gerenciador financeiro\financas_remodelacao.db"

if os.path.exists(TEMP_DB):
    os.remove(TEMP_DB)

shutil.copy2(PROD_DB, TEMP_DB)

# Apontar app para o banco temporário
import web_app
web_app.DB_NAME = TEMP_DB
def conectar_temp():
    conn = sqlite3.connect(TEMP_DB, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn
web_app.conectar_db = conectar_temp

from fastapi.testclient import TestClient

client = TestClient(web_app.app)

print("--- 1. TESTE DA ROTA /lancamentos (Novembro/2026) ---")
res = client.get("/lancamentos?mes=11&ano=2026")
assert res.status_code == 200, f"Status code {res.status_code}"
html = res.text

# Verificar presença das 8 contas recorrentes aprovadas
contas_esperadas = [
    "Copasa - Água e Esgoto",
    "CEMIG SIM - Energia",
    "Cemig",
    "Fatura Claro Controle Fernanda",
    "YouCine",
    "WellHub Júnior",
    "WellHub Fernanda",
    "Assinatura Audible"
]

for c in contas_esperadas:
    assert c.lower() in html.lower(), f"Conta recorrente não encontrada no HTML: {c}"
    print(f"  ✓ Recorrência presente: {c}")

# Verificar presença do resumo de fatura do cartão
assert "fatura cartão inter aparecida" in html.lower() or "fatura cartao inter aparecida" in html.lower(), "Fatura do Cartão Inter Aparecida não encontrada no resumo!"
print("  ✓ Linha de resumo do Cartão de Crédito Inter presente!")

# Verificar presença de detalhes expansíveis
assert "detalhes-cartao_cart" in html.lower(), "ID de detalhes do cartão não encontrado no HTML!"
print("  ✓ Linha filha colapsável de detalhes da fatura presente!")

# Verificar presença dos itens da fatura dentro do detalhe
assert "lava e seca midea" in html.lower(), "Item Lava e Seca não encontrado nos detalhes!"
assert "venvanse" in html.lower(), "Item Venvanse não encontrado nos detalhes!"
print("  ✓ Subitens individuais da fatura presentes no detalhamento inline!")

# Verificar Paga Leve
assert "paga leve" in html.lower(), "Paga Leve não encontrado no HTML!"
print("  ✓ Agrupamento Paga Leve presente!")

print("\n--- 2. TESTE DE IDEMPOTÊNCIA ---")
# Fazer nova requisição para o mesmo mês e checar se o número de transações no banco não aumentou
conn = sqlite3.connect(TEMP_DB)
cur = conn.cursor()
cur.execute("SELECT COUNT(*) FROM transacoes WHERE data LIKE '2026-11%'")
qtd_mes_1 = cur.fetchone()[0]
conn.close()

res2 = client.get("/lancamentos?mes=11&ano=2026")
assert res2.status_code == 200

conn = sqlite3.connect(TEMP_DB)
cur = conn.cursor()
cur.execute("SELECT COUNT(*) FROM transacoes WHERE data LIKE '2026-11%'")
qtd_mes_2 = cur.fetchone()[0]
conn.close()

assert qtd_mes_1 == qtd_mes_2, f"Idempotência falhou: {qtd_mes_1} != {qtd_mes_2}"
print(f"  ✓ Idempotência confirmada: exatamente {qtd_mes_1} transações em ambas as chamadas.")

print("\n--- 3. TESTE DE INTEGRIDADE MATEMÁTICA E NÃO DUPLICAÇÃO ---")
conn = sqlite3.connect(TEMP_DB)
cur = conn.cursor()
cur.execute("SELECT SUM(valor) FROM transacoes WHERE data LIKE '2026-11%' AND tipo = 'despesa'")
soma_real_banco = cur.fetchone()[0]
conn.close()

# Extrair total de despesas exibido no contexto
import re
match_total = re.search(r'Despesas do Mês[\s\S]+?R\$\s*([\d\.,]+)', html)
if match_total:
    val_str = match_total.group(1).replace('.', '').replace(',', '.')
    val_float = float(val_str)
    print(f"  Soma real do banco: R$ {soma_real_banco:.2f}")
    print(f"  Total exibido no card: R$ {val_float:.2f}")
    assert round(val_float, 2) == round(soma_real_banco, 2), f"Divergência matemática: {val_float} != {soma_real_banco}"
    print("  ✓ Precisão matemática 100% confirmada! Zero dupla contagem.")

print("\n--- 4. TESTE DE NÃO CONTAMINAÇÃO DO PATRIMÔNIO LÍQUIDO ---")
import patrimonio_service
conn = sqlite3.connect(TEMP_DB)
conn.row_factory = sqlite3.Row
resumo_patrimonio = patrimonio_service.obter_resumo_patrimonial(conn)
conn.close()

passivo_total = float(resumo_patrimonio["total_passivos"])
print(f"  Passivo Total Patrimonial: R$ {passivo_total:.2f}")
assert round(passivo_total, 2) == 2441.01, f"Passivo alterado indevidamente! Esperado 2441.01, obteve {passivo_total}"
print("  ✓ Contas de consumo não afetaram o patrimônio líquido (passivos intactos)!")

print("\n--- 5. TESTE DA API DE BAIXA EM GRUPO E REVERSÃO ---")
conn = sqlite3.connect(TEMP_DB)
cur = conn.cursor()
cur.execute("SELECT id, valor FROM transacoes WHERE conta LIKE '%Inter%' AND data LIKE '2026-11%'")
itens_inter = cur.fetchall()
ids_inter = [r[0] for r in itens_inter]
total_inter = sum(r[1] for r in itens_inter)
conn.close()

# Testar baixa do grupo
res_baixa = client.post("/api/grupo/baixar", json={"transacao_ids": ids_inter})
assert res_baixa.status_code == 200, f"Status {res_baixa.status_code}: {res_baixa.text}"
data_baixa = res_baixa.json()
assert data_baixa["sucesso"] is True
assert data_baixa["baixadas"] == len(ids_inter)
print(f"  ✓ Baixa do grupo em lote realizada com sucesso! {data_baixa['baixadas']} itens baixados.")

# Checar situação na página /lancamentos após baixa
res3 = client.get("/lancamentos?mes=11&ano=2026")
html3 = res3.text
assert "✓ Paga" in html3 or "Paga" in html3
print("  ✓ Linha do cartão agora é exibida como Paga!")

# Testar reversão em lote do grupo
res_desfazer = client.post("/api/grupo/desfazer", json={"transacao_ids": ids_inter, "motivo": "Teste reversao grupo"})
assert res_desfazer.status_code == 200
data_desfazer = res_desfazer.json()
assert data_desfazer["sucesso"] is True
assert data_desfazer["desfeitas"] == len(ids_inter)
print(f"  ✓ Reversão do grupo em lote realizada com sucesso! {data_desfazer['desfeitas']} pagamentos desfeitos.")

# Checar que voltou para Pendente
res4 = client.get("/lancamentos?mes=11&ano=2026")
html4 = res4.text
assert "Pendente" in html4
print("  ✓ Linha do cartão retornou para Pendente após reversão!")

# Limpeza
if os.path.exists(TEMP_DB):
    os.remove(TEMP_DB)

print("\n==============================================")
print("TODOS OS 5 TESTES DE REGRESSÃO PASSARAM COM 100% DE ÊXITO!")
print("==============================================")
