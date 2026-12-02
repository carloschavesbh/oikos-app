# -*- coding: utf-8 -*-
import sqlite3
import os
import glob

base_dir = os.path.abspath(".")
dbs = glob.glob(os.path.join(base_dir, "*.db"))
print("Bancos encontrados no projeto:")
for db in dbs:
    sz = os.path.getsize(db) / 1024
    mtime = os.path.getmtime(db)
    import datetime
    dt = datetime.datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")
    print(f"  {os.path.basename(db)}: {sz:.1f} KB (Modificado: {dt})")

# Verificar integridade e contagem de tabelas em financas_remodelacao.db
conn = sqlite3.connect("financas_remodelacao.db")
cur = conn.cursor()
cur.execute("SELECT count(*) FROM transacoes")
qtd_trans = cur.fetchone()[0]
cur.execute("SELECT count(*) FROM bens")
qtd_bens = cur.fetchone()[0]
cur.execute("SELECT count(*) FROM cofrinhos")
qtd_cof = cur.fetchone()[0]
cur.execute("SELECT count(*) FROM turnos")
qtd_turnos = cur.fetchone()[0]
conn.close()

print(f"\nContagens em financas_remodelacao.db:")
print(f"  Transações: {qtd_trans}")
print(f"  Bens: {qtd_bens}")
print(f"  Cofrinhos: {qtd_cof}")
print(f"  Turnos: {qtd_turnos}")

