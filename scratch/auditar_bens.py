import sys
sys.path.insert(0, '.')
import sqlite3

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')

print("==================================================")
print("VERIFICAR BENS EM FINANCAS_CASA.DB (PRODUÇÃO)")
print("==================================================")
conn_casa = sqlite3.connect('financas_casa.db')
cur_c = conn_casa.cursor()
cur_c.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='bens'")
tab_bens_casa = cur_c.fetchall()
print("Tabela bens em financas_casa.db:", tab_bens_casa)
if tab_bens_casa:
    cur_c.execute("SELECT * FROM bens")
    print("Registros em financas_casa.db / bens:", cur_c.fetchall())
conn_casa.close()

print("\n==================================================")
print("VERIFICAR BENS EM FINANCAS_REMODELACAO.DB")
print("==================================================")
conn_rem = sqlite3.connect('financas_remodelacao.db')
conn_rem.row_factory = sqlite3.Row
cur_r = conn_rem.cursor()
cur_r.execute("SELECT * FROM bens")
for r in cur_r.fetchall():
    print(dict(r))

print("\n--- Histórico de avaliações dos bens em remodelacao ---")
cur_r.execute("SELECT * FROM bens_avaliacoes")
for r in cur_r.fetchall():
    print(dict(r))

conn_rem.close()
