import sqlite3
import shutil
import os
import sys

sys.path.insert(0, os.path.abspath("."))

db_ref = r"C:\Users\carlo\Downloads\OIKOS_BACKUP_PRE_REMODELACAO_20261101\database\financas_casa_backup_consistente_20261101.db"
temp_db = r"scratch\test_migracao_simulada.db"

if os.path.exists(temp_db):
    os.remove(temp_db)

shutil.copy2(db_ref, temp_db)

print("Copia temporaria criada. Testando execucao de inicializacao dos servicos...")

import saldo_service
import planejamento_service
import planejamento_anual_service
import patrimonio_service
import objetivos_service
import conciliacao_service

conn = sqlite3.connect(temp_db)

# Executar inits
patrimonio_service.init_db(conn)
objetivos_service.init_objetivos_db(conn)
conciliacao_service.init_conciliacao_db(conn)
planejamento_anual_service.init_db(conn)

conn.close()

# Verificar integridade e contagem
chk_conn = sqlite3.connect(temp_db)
integrity = chk_conn.execute("PRAGMA integrity_check;").fetchall()
count_trans = chk_conn.execute("SELECT COUNT(*) FROM transacoes;").fetchone()[0]

tables = [r[0] for r in chk_conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;").fetchall()]
chk_conn.close()

print(f"Integridade pos-migracao: {integrity}")
print(f"Total de transacoes intactas: {count_trans}")
print(f"Tabelas criadas com sucesso ({len(tables)} tabelas): {tables}")

if os.path.exists(temp_db):
    os.remove(temp_db)
print("Teste em banco temporario concluido com sucesso!")
