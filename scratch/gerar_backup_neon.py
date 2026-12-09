import json
import os
from datetime import date, datetime
from decimal import Decimal
import database

def _default(obj):
    if isinstance(obj, (datetime, date)):
        return obj.isoformat()
    if isinstance(obj, Decimal):
        return float(obj)
    return str(obj)

conn = database.conectar_db_hibrido()
cur = conn.cursor()

cur.execute("""
    SELECT table_name
    FROM information_schema.tables
    WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
    ORDER BY table_name
""")
tables = [r[0] for r in cur.fetchall()]

backup = {"gerado_em": datetime.now().isoformat(), "tabelas": {}}
for t in tables:
    cur.execute(f'SELECT * FROM "{t}"')
    cols = [d[0] for d in cur.description]
    rows = [dict(zip(cols, r)) for r in cur.fetchall()]
    backup["tabelas"][t] = rows

out_path = os.path.join("scratch", "backup_neon_privado.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(backup, f, ensure_ascii=False, default=_default)

conn.close()
print(f"Backup Neon JSON salvo em {out_path} ({os.path.getsize(out_path)} bytes, {len(tables)} tabelas)")
