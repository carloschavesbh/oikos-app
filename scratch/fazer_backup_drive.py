import sqlite3
import os
import sys
sys.path.insert(0, os.path.abspath('.'))
import datetime
from web_app import conectar_db

conn = conectar_db()
cur = conn.cursor()
cur.execute('PRAGMA database_list')
db_info = cur.fetchall()
print('Database list:', db_info)
main_db_path = db_info[0][2]
print('Main DB Path:', main_db_path)

ts = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
backup_dir = r'C:\Users\carlo\Downloads\OIKOS_BACKUP_VERSAO_PESSOAL_ATUAL_20261103'
os.makedirs(backup_dir, exist_ok=True)
backup_path = os.path.join(backup_dir, f'financas_remodelacao_backup_pre_drive_abastecimentos_{ts}.db')

b_conn = sqlite3.connect(backup_path)
conn.backup(b_conn)
b_conn.close()

# Validação do backup
b_conn = sqlite3.connect(backup_path)
b_cur = b_conn.cursor()
b_cur.execute('PRAGMA integrity_check')
check = b_cur.fetchone()
print('Integrity check backup:', check)

b_cur.execute('SELECT COUNT(*) FROM transacoes')
cnt_trans = b_cur.fetchone()[0]
print('Total transacoes no backup:', cnt_trans)

b_cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = [r[0] for r in b_cur.fetchall()]
print('Tabelas relacionadas:', [t for t in tables if any(k in t.lower() for k in ['driv', 'abast', 'combust', 'veic', 'trans'])])

b_conn.close()
conn.close()
print('Backup gerado com sucesso em:', backup_path)
