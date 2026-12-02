import sqlite3

db_remote_ref = r"C:\Users\carlo\Downloads\OIKOS_BACKUP_PRE_REMODELACAO_20261101\database\financas_casa_backup_consistente_20261101.db"
db_local = r"financas_remodelacao.db"

conn_rem = sqlite3.connect(db_remote_ref)
conn_loc = sqlite3.connect(db_local)

cur_rem = conn_rem.cursor()
cur_loc = conn_loc.cursor()

trans_rem_ids = set(r[0] for r in cur_rem.execute("SELECT id FROM transacoes;").fetchall())
trans_loc_ids = set(r[0] for r in cur_loc.execute("SELECT id FROM transacoes;").fetchall())

exclusive_loc = trans_loc_ids - trans_rem_ids
exclusive_rem = trans_rem_ids - trans_loc_ids

print(f"IDs exclusivos no local ({len(exclusive_loc)}): {sorted(list(exclusive_loc))}")
for tid in sorted(list(exclusive_loc)):
    row = cur_loc.execute("SELECT id, data, descricao, valor, categoria, pago, tipo, subcategoria, titular FROM transacoes WHERE id = ?", (tid,)).fetchone()
    print(f"  ID {row[0]}: {row[1]} | {row[2]} | R$ {row[3]:.2f} | {row[4]} | Pago={row[5]} | Tipo={row[6]} | Subcat={row[7]} | Titular={row[8]}")

print(f"\nIDs exclusivos no remoto ({len(exclusive_rem)}): {sorted(list(exclusive_rem))}")

# Verificar se ha transacoes com campos alterados entre os que tem o mesmo ID
common_ids = trans_rem_ids.intersection(trans_loc_ids)
changed = []
for cid in common_ids:
    r_rem = cur_rem.execute("SELECT data, descricao, valor, categoria, pago, tipo FROM transacoes WHERE id = ?", (cid,)).fetchone()
    r_loc = cur_loc.execute("SELECT data, descricao, valor, categoria, pago, tipo FROM transacoes WHERE id = ?", (cid,)).fetchone()
    if r_rem != r_loc:
        changed.append((cid, r_rem, r_loc))

print(f"\nTotal com mesmo ID mas dados alterados: {len(changed)}")
for c in changed[:15]:
    print(f"  ID {c[0]}:")
    print(f"    Remoto (pre-remodelacao): {c[1]}")
    print(f"    Local  (remodelacao)    : {c[2]}")

conn_rem.close()
conn_loc.close()
