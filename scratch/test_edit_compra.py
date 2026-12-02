import sys, os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.getcwd())

from fastapi.testclient import TestClient
from web_app import app
import sqlite3

client = TestClient(app)

# Test editing purchase 2720
payload = {
    "id": 2720,
    "descricao": "Lava e Seca",
    "valor": 333.00,
    "juros": 0.0,
    "data_compra": "2026-06-12",
    "data": "2026-11-07",
    "categoria": "Habitação",
    "subcategoria": "Manutenção e Reparos",
    "titular": "Família"
}

resp = client.post("/api/cartoes/compras/2720/editar", json=payload)
print("Edit 2720 status:", resp.status_code, resp.json())

# Check in DB
conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()
c.execute("SELECT id, descricao, valor, categoria, subcategoria, titular, ref_externa FROM transacoes WHERE id = 2720")
print("DB item 2720:", c.fetchone())
conn.close()

