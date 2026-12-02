import sqlite3
import shutil
import datetime

db_origem = "financas_remodelacao.db"
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
backup_dir = r"C:\Users\carlo\Downloads\OIKOS_BACKUP_VERSAO_PESSOAL_ATUAL_20261103"
backup_path = f"{backup_dir}\\financas_remodelacao_backup_pre_ciclo_faturas_{timestamp}.db"

# Verifica integridade antes do backup
conn = sqlite3.connect(db_origem)
res = conn.execute("PRAGMA integrity_check").fetchone()[0]
assert res == "ok", f"Integridade falhou: {res}"

# Realiza backup online seguro
backup_conn = sqlite3.connect(backup_path)
conn.backup(backup_conn)
backup_conn.close()
conn.close()

# Verifica integridade do backup
check_conn = sqlite3.connect(backup_path)
check_res = check_conn.execute("PRAGMA integrity_check").fetchone()[0]
total_tx = check_conn.execute("SELECT count(*) FROM transacoes").fetchone()[0]
check_conn.close()

print(f"Backup realizado com sucesso: {backup_path}")
print(f"Integridade: {check_res}, Total transações: {total_tx}")

