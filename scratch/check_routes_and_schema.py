# -*- coding: utf-8 -*-
import os
import sys
import sqlite3

sys.path.insert(0, os.path.abspath("."))
import web_app

conn = sqlite3.connect("financas_remodelacao.db")
cur = conn.cursor()
cur.execute("PRAGMA table_info(bens)")
print("Colunas de bens:", [r[1] for r in cur.fetchall()])
conn.close()

print("\nRotas de POST do web_app:")
for route in web_app.app.routes:
    if hasattr(route, "methods") and "POST" in route.methods:
        print(f"  {route.path}")
