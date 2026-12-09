import json
import os
import sqlite3
import saldo_service
from conciliacao_service import parse_csv_mercado_pago, sugerir_classificacao_e_matching
from scratch.importar_extrato_mp import CSV_TEXTO

with open("scratch/backup_neon_privado.json", "r", encoding="utf-8") as f:
    bkp = json.load(f)

db_path = "scratch/copia_teste_mp.db"
if os.path.exists(db_path):
    os.remove(db_path)

conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# Criar tabelas mínimas para o teste isolado
cur.execute("""
CREATE TABLE contas_config (id INTEGER PRIMARY KEY, nome TEXT, tipo TEXT, cor TEXT)
""")
cur.execute("""
CREATE TABLE ajustes_saldo (
    id INTEGER PRIMARY KEY, conta_id INTEGER, data TEXT, saldo_informado_centavos INTEGER,
    saldo_calculado_centavos INTEGER, diferenca_centavos INTEGER, tipo TEXT,
    transacoes_contempladas_ids TEXT, status TEXT, motivo TEXT, criado_em TEXT
)
""")
cur.execute("""
CREATE TABLE cofrinhos (id INTEGER PRIMARY KEY, nome TEXT, saldo_confirmado REAL, finalidade TEXT)
""")
cur.execute("""
CREATE TABLE transacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT, data TEXT, data_liquidacao TEXT, descricao TEXT,
    valor REAL, tipo TEXT, categoria TEXT, subcategoria TEXT, conta TEXT, conta_id INTEGER,
    pago INTEGER, status_pagamento TEXT, conciliado_com_extrato INTEGER, origem TEXT,
    id_externo TEXT, afeta_saldo_bancario INTEGER DEFAULT 1, valor_pago REAL, conta_destino_id INTEGER
)
""")

for r in bkp["tabelas"]["contas_config"]:
    cur.execute("INSERT INTO contas_config (id, nome, tipo, cor) VALUES (?, ?, ?, ?)", (r["id"], r["nome"], r.get("tipo"), r.get("cor")))
for r in bkp["tabelas"]["ajustes_saldo"]:
    cur.execute("""INSERT INTO ajustes_saldo (id, conta_id, data, saldo_informado_centavos, saldo_calculado_centavos, diferenca_centavos, tipo, transacoes_contempladas_ids, status, motivo, criado_em)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (r["id"], r["conta_id"], r["data"], r["saldo_informado_centavos"], r.get("saldo_calculado_centavos"), r.get("diferenca_centavos"), r.get("tipo"), r.get("transacoes_contempladas_ids"), r.get("status"), r.get("motivo"), r.get("criado_em")))
for r in bkp["tabelas"]["cofrinhos"]:
    cur.execute("INSERT INTO cofrinhos (id, nome, saldo_confirmado, finalidade) VALUES (?, ?, ?, ?)", (r["id"], r["nome"], r["saldo_confirmado"], r.get("finalidade")))
for r in bkp["tabelas"]["transacoes"]:
    cur.execute("""INSERT INTO transacoes (id, data, data_liquidacao, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, status_pagamento, conciliado_com_extrato, origem, id_externo, afeta_saldo_bancario)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (r["id"], r["data"], r.get("data_liquidacao"), r["descricao"], r["valor"], r["tipo"], r.get("categoria"), r.get("subcategoria"), r.get("conta"), r.get("conta_id"), r.get("pago"), r.get("status_pagamento"), r.get("conciliado_com_extrato"), r.get("origem"), r.get("id_externo"), r.get("afeta_saldo_bancario", 1)))

# Criar índice único parcial na cópia
cur.execute("""
CREATE UNIQUE INDEX IF NOT EXISTS idx_transacoes_id_externo_unico
ON transacoes (id_externo)
WHERE id_externo IS NOT NULL AND id_externo != ''
""")
conn.commit()

saldo_antes = saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"]
cur.execute("SELECT nome, saldo_confirmado FROM cofrinhos WHERE LOWER(nome) LIKE '%mercado livre%' OR LOWER(nome) LIKE '%virada%'")
cofrinhos_antes = [tuple(r) for r in cur.fetchall()]

# Testar matching com a correção
dados_csv = parse_csv_mercado_pago(CSV_TEXTO)
itens_csv = dados_csv["transacoes"]

cur.execute("SELECT id, data, descricao, valor, tipo, categoria, subcategoria, conta, pago, status_pagamento, id_externo FROM transacoes WHERE conta_id = 1 AND data >= '2026-11-27' AND data <= '2026-12-08'")
tx_db = [dict(r) for r in cur.fetchall()]

novos_1 = []
ignorados_1 = 0
for it in itens_csv:
    sug = sugerir_classificacao_e_matching(it, tx_db, [])
    if sug["acao_sugerida"] == "ignorar":
        ignorados_1 += 1
    else:
        novos_1.append((it, sug))

print(f"Passada 1: ignorados_por_id={ignorados_1}, novos_a_importar={len(novos_1)}")
for it, sug in novos_1:
    print(f"  -> Novo: {it['data']} | {it['ref_id']} | R$ {it['valor']:.2f} | acao={sug['acao_sugerida']} | {it['descricao'][:45]}")
    cur.execute("""
        INSERT INTO transacoes (data, data_liquidacao, descricao, valor, tipo, categoria, conta, conta_id, pago, status_pagamento, conciliado_com_extrato, origem, id_externo)
        VALUES (?, ?, ?, ?, ?, ?, 'Mercado Pago', 1, 1, 'pago', 1, 'Teste Copia CSV', ?)
    """, (it["data"], it["data"], it["descricao"][:120], it["valor"], "transferencia" if sug["acao_sugerida"] == "transferencia" else it["tipo"], sug["categoria_sugerida"], f"mp_{it['ref_id']}"))
conn.commit()

# Passada 2 (repetição)
cur.execute("SELECT id, data, descricao, valor, tipo, categoria, subcategoria, conta, pago, status_pagamento, id_externo FROM transacoes WHERE conta_id = 1 AND data >= '2026-11-27' AND data <= '2026-12-08'")
tx_db_2 = [dict(r) for r in cur.fetchall()]
novos_2 = [it for it in itens_csv if sugerir_classificacao_e_matching(it, tx_db_2, [])["acao_sugerida"] != "ignorar"]
print(f"Passada 2 (repetição): novos_a_importar={len(novos_2)} (esperado: 0)")

saldo_depois = saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"]
cur.execute("SELECT nome, saldo_confirmado FROM cofrinhos WHERE LOWER(nome) LIKE '%mercado livre%' OR LOWER(nome) LIKE '%virada%'")
cofrinhos_depois = [tuple(r) for r in cur.fetchall()]
cur.execute("SELECT COUNT(*) FROM transacoes WHERE conta_id = 1 AND data >= '2026-11-27' AND data <= '2026-12-08' AND pago = 0")
pendentes_depois = cur.fetchone()[0]

print(f"Saldo MP antes={saldo_antes} | depois={saldo_depois}")
print(f"Cofrinhos antes={cofrinhos_antes} | depois={cofrinhos_depois}")
print(f"Pendentes (pago=0) mantidos={pendentes_depois}")
conn.close()
