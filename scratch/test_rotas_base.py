# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, os.path.abspath("."))
os.environ["DB_PATH"] = "financas_remodelacao.db"
import web_app
from starlette.testclient import TestClient

client = TestClient(web_app.app)
urls = ["/", "/motorista", "/lancamentos", "/contas", "/cartoes", "/missoes", "/patrimonio", "/bens", "/pagaleve", "/planejamento"]

for u in urls:
    resp = client.get(u)
    assert resp.status_code == 200, f"Erro em {u}: {resp.status_code}"
    print(f"[OK 200] {u} (tam: {len(resp.text)} bytes)")

print("\nTodas as rotas abriram perfeitamente com a nova Sidebar e layout base!")

