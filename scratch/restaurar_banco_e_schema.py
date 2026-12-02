# -*- coding: utf-8 -*-
import shutil
import sqlite3

backup_path = r"C:\Users\carlo\Downloads\OIKOS_BACKUP_VERSAO_PESSOAL_ATUAL_20261103\financas_remodelacao_backup_pre_split_pagamento_20261104_084600.db"
target_path = "financas_remodelacao.db"

# 1. Restaura fielmente o banco limpo do backup pré-split
shutil.copy2(backup_path, target_path)

# 2. Garante as colunas de split adicionadas de forma segura e idempotente
conn = sqlite3.connect(target_path)
cur = conn.cursor()
cur.execute("PRAGMA table_info(veiculo_abastecimentos)")
cols = [c[1] for c in cur.fetchall()]
novas = [
    ('split_pagamento', 'INTEGER DEFAULT 0'),
    ('conta_2', 'TEXT DEFAULT NULL'),
    ('conta_2_id', 'INTEGER DEFAULT NULL'),
    ('valor_pago_1', 'REAL DEFAULT NULL'),
    ('valor_pago_2', 'REAL DEFAULT NULL'),
    ('transacao_2_id', 'INTEGER DEFAULT NULL'),
]
for c_nome, c_tipo in novas:
    if c_nome not in cols:
        cur.execute(f"ALTER TABLE veiculo_abastecimentos ADD COLUMN {c_nome} {c_tipo}")
conn.commit()

# Verifica integridade
res_check = cur.execute("PRAGMA integrity_check").fetchone()[0]
total_tr = cur.execute("SELECT COUNT(*) FROM transacoes").fetchone()[0]
total_ab = cur.execute("SELECT COUNT(*) FROM veiculo_abastecimentos").fetchone()[0]
conn.close()

print(f"Restauração e Schema Split concluídos! Integridade: {res_check} | Transações: {total_tr} | Abastecimentos: {total_ab}")

