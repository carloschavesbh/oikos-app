# -*- coding: utf-8 -*-
import os
import sys

sys.path.insert(0, os.path.abspath("."))
os.environ["DB_PATH"] = "financas_remodelacao.db"
import web_app
from starlette.testclient import TestClient

client = TestClient(web_app.app)
out_dir = os.path.abspath("scratch/capturas_recuperadas")
os.makedirs(out_dir, exist_ok=True)

telas = [
    ("01_visao_geral_recuperada.html", "/"),
    ("02_planejamento_recuperado.html", "/planejamento"),
    ("03_meus_bens_recuperado.html", "/bens"),
    ("04_meu_patrimonio_recuperado.html", "/patrimonio"),
    ("05_pagaleve_recuperado.html", "/pagaleve"),
    ("06_oikos_drive_recuperado.html", "/motorista")
]

for filename, url in telas:
    resp = client.get(url)
    dest = os.path.join(out_dir, filename)
    with open(dest, "w", encoding="utf-8") as f:
        f.write(resp.text)
    sz = os.path.getsize(dest) / 1024
    print(f"Snapshot recuperado salvo: {filename} ({sz:.1f} KB) - HTTP {resp.status_code}")

print("\nSnapshots HTML gravados em scratch/capturas_recuperadas com sucesso!")

