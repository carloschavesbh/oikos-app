import json
import os
import sqlite3
import saldo_service
from conciliacao_service import processar_previa_importacao, registrar_lote_pendente, aplicar_lote_conciliacao
from scratch.importar_extrato_mp import CSV_TEXTO

# Criar cópia limpa a partir do backup JSON do Neon (saldo inicial = 147.74)
with open("scratch/backup_neon_privado.json", "r", encoding="utf-8") as f:
    bkp = json.load(f)

db_path = "scratch/copia_limpa_neon.db"
if os.path.exists(db_path):
    os.remove(db_path)

conn = sqlite3.connect(db_path)
cur = conn.cursor()

cur.execute("CREATE TABLE contas_config (id INTEGER PRIMARY KEY, nome TEXT, tipo TEXT, cor TEXT)")
cur.execute("""CREATE TABLE ajustes_saldo (
    id INTEGER PRIMARY KEY, conta_id INTEGER, data TEXT, saldo_informado_centavos INTEGER,
    saldo_calculado_centavos INTEGER, diferenca_centavos INTEGER, tipo TEXT,
    transacoes_contempladas_ids TEXT, status TEXT, motivo TEXT, criado_em TEXT
)""")
cur.execute("CREATE TABLE cofrinhos (id INTEGER PRIMARY KEY, nome TEXT, saldo_confirmado REAL, finalidade TEXT)")
cur.execute("""CREATE TABLE transacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT, data_liquidacao TEXT, descricao TEXT,
    valor REAL, tipo TEXT, categoria TEXT, subcategoria TEXT, conta TEXT, conta_id INTEGER,
    pago INTEGER, status_pagamento TEXT, conciliado_com_extrato INTEGER, origem TEXT,
    id_externo TEXT, ref_externa TEXT, lote_importacao_id INTEGER,
    afeta_saldo_bancario INTEGER DEFAULT 1, valor_pago REAL, conta_destino_id INTEGER
)""")
src_schema = sqlite3.connect("financas_casa.db")
for tbl in ("lotes_importacao", "lote_itens_conciliacao"):
    ddl = src_schema.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (tbl,)).fetchone()[0]
    cur.execute(ddl)
src_schema.close()
try:
    cur.execute("ALTER TABLE lotes_importacao ADD COLUMN saldo_final REAL")
except Exception:
    pass

for r in bkp["tabelas"]["contas_config"]:
    cur.execute("INSERT INTO contas_config (id, nome, tipo, cor) VALUES (?, ?, ?, ?)", (r["id"], r["nome"], r.get("tipo"), r.get("cor")))
for r in bkp["tabelas"]["ajustes_saldo"]:
    cur.execute("INSERT INTO ajustes_saldo (id, conta_id, data, saldo_informado_centavos, saldo_calculado_centavos, diferenca_centavos, tipo, transacoes_contempladas_ids, status, motivo, criado_em) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (r["id"], r["conta_id"], r["data"], r["saldo_informado_centavos"], r.get("saldo_calculado_centavos"), r.get("diferenca_centavos"), r.get("tipo"), r.get("transacoes_contempladas_ids"), r.get("status"), r.get("motivo"), r.get("criado_em")))
for r in bkp["tabelas"]["cofrinhos"]:
    cur.execute("INSERT INTO cofrinhos (id, nome, saldo_confirmado, finalidade) VALUES (?, ?, ?, ?)", (r["id"], r["nome"], r["saldo_confirmado"], r.get("finalidade")))
for r in bkp["tabelas"]["transacoes"]:
    cur.execute("INSERT INTO transacoes (id, data, data_liquidacao, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, status_pagamento, conciliado_com_extrato, origem, id_externo, afeta_saldo_bancario, valor_pago, conta_destino_id) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (r["id"], r["data"], r.get("data_liquidacao"), r["descricao"], r["valor"], r["tipo"], r.get("categoria"), r.get("subcategoria"), r.get("conta"), r.get("conta_id"), r.get("pago"), r.get("status_pagamento"), r.get("conciliado_com_extrato"), r.get("origem"), r.get("id_externo"), r.get("afeta_saldo_bancario", 1), r.get("valor_pago"), r.get("conta_destino_id")))
conn.commit()

saldo_antes = saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"]
cur.execute("SELECT nome, saldo_confirmado FROM cofrinhos WHERE LOWER(nome) LIKE '%mercado livre%' OR LOWER(nome) LIKE '%virada%' ORDER BY id")
cofres_antes = cur.fetchall()

# Passada 1
p1 = processar_previa_importacao(CSV_TEXTO.encode("utf-8"), "extrato_neon_1.csv", "Mercado Pago", conn)
lote1 = registrar_lote_pendente(p1, conn)
r1 = aplicar_lote_conciliacao(lote1, [], conn)
saldo_1 = saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"]
cur.execute("SELECT nome, saldo_confirmado FROM cofrinhos WHERE LOWER(nome) LIKE '%mercado livre%' OR LOWER(nome) LIKE '%virada%' ORDER BY id")
cofres_1 = cur.fetchall()

# Passada 2 (mesmo extrato)
p2 = processar_previa_importacao(CSV_TEXTO.encode("utf-8"), "extrato_neon_2.csv", "Mercado Pago", conn)
lote2 = registrar_lote_pendente(p2, conn)
r2 = aplicar_lote_conciliacao(lote2, [], conn)
saldo_2 = saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"]
cur.execute("SELECT nome, saldo_confirmado FROM cofrinhos WHERE LOWER(nome) LIKE '%mercado livre%' OR LOWER(nome) LIKE '%virada%' ORDER BY id")
cofres_2 = cur.fetchall()

# Teste de reconfirmação do lote1
try:
    aplicar_lote_conciliacao(lote1, [], conn)
    reconf_ok = "FALHOU (permitiu reconfirmar)"
except ValueError as e:
    reconf_ok = f"OK (bloqueado: {e})"

print(f"Passada 1: lote={lote1} resumo={r1}")
print(f"Passada 2: lote={lote2} resumo={r2}")
print(f"Reconfirmacao lote1: {reconf_ok}")
print(f"Saldo MP: antes={saldo_antes} | apos_1={saldo_1} | apos_2={saldo_2}")
print(f"Cofrinhos antes={cofres_antes} | apos_1={cofres_1} | apos_2={cofres_2}")
conn.close()
