import sqlite3
import datetime
import os

src = "financas_remodelacao.db"
timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
dst = f"financas_remodelacao_backup_pre_visao_geral_{timestamp}.db"

sconn = sqlite3.connect(src)
dconn = sqlite3.connect(dst)
sconn.backup(dconn)
dconn.close()
sconn.close()

size = os.path.getsize(dst)
print(f"Backup consistente criado com sucesso: {dst} ({size} bytes)")

