# -*- coding: utf-8 -*-
import os
import sys
import shutil
import sqlite3

sys.path.insert(0, os.path.abspath("."))

from fastapi.testclient import TestClient
from web_app import app, DB_PATH

CSV_PATH = r"c:\Users\carlo\Downloads\extrato outubro Mercado Pago.csv"
TEST_DB = r"c:\Users\carlo\Downloads\Gerenciador financeiro\scratch\test_api_conciliacao.db"

def test_api():
    print("=== TESTE DOS ENDPOINTS DE CONCILIAÇÃO VIA TESTCLIENT ===")

    # Configurar banco de teste
    if os.path.exists(TEST_DB):
        os.remove(TEST_DB)
    shutil.copy2("financas_remodelacao.db", TEST_DB)

    # Sobrescrever temporariamente o DB_PATH no web_app
    import web_app
    original_db = web_app.DB_PATH
    web_app.DB_PATH = TEST_DB

    try:
        client = TestClient(app)

        # 1. Testar GET /conciliacao
        r = client.get("/conciliacao")
        print(f"[1] GET /conciliacao: status={r.status_code}")
        assert r.status_code == 200
        assert "Conciliação Bancária" in r.text

        # 2. Testar POST /api/conciliacao/upload
        with open(CSV_PATH, "rb") as f:
            file_bytes = f.read()

        r_upload = client.post(
            "/api/conciliacao/upload",
            files={"arquivo": ("extrato outubro Mercado Pago.csv", file_bytes, "text/csv")},
            data={"conta": "Mercado Pago"}
        )
        print(f"[2] POST /api/conciliacao/upload: status={r_upload.status_code}")
        assert r_upload.status_code == 200
        previa = r_upload.json()
        print(f"    Total transações: {previa['total_transacoes']}")
        assert previa["total_transacoes"] == 125

        # 3. Testar POST /api/conciliacao/salvar_rascunho
        r_rascunho = client.post("/api/conciliacao/salvar_rascunho", json=previa)
        print(f"[3] POST /api/conciliacao/salvar_rascunho: status={r_rascunho.status_code}")
        assert r_rascunho.status_code == 200
        lote_id = r_rascunho.json()["lote_id"]
        print(f"    Lote salvo ID: {lote_id}")

        # 4. Testar GET /api/conciliacao/lotes
        r_lotes = client.get("/api/conciliacao/lotes")
        print(f"[4] GET /api/conciliacao/lotes: status={r_lotes.status_code}")
        assert r_lotes.status_code == 200
        assert len(r_lotes.json()["lotes"]) >= 1

        # 5. Testar GET /api/conciliacao/visao_anual
        r_visao = client.get("/api/conciliacao/visao_anual?ano=2026")
        print(f"[5] GET /api/conciliacao/visao_anual: status={r_visao.status_code}")
        assert r_visao.status_code == 200
        visao_data = r_visao.json()
        assert len(visao_data["meses"]) == 12

        # 6. Testar POST /api/conciliacao/confirmar
        decisoes = [
            {
                "item_id": i + 1,
                "acao": it["acao_sugerida"],
                "transacao_id": it["transacao_id_sugerida"],
                "categoria": it["categoria_sugerida"],
                "subcategoria": it["subcategoria_sugerida"],
                "motivo": "Teste automatizado"
            }
            for i, it in enumerate(previa["itens"])
        ]
        r_conf = client.post("/api/conciliacao/confirmar", json={"lote_id": lote_id, "decisoes": decisoes})
        print(f"[6] POST /api/conciliacao/confirmar: status={r_conf.status_code}")
        assert r_conf.status_code == 200
        print(f"    Resumo confirmação: {r_conf.json()['resumo']}")

        # 7. Testar POST /api/conciliacao/reverter
        r_rev = client.post("/api/conciliacao/reverter", json={"lote_id": lote_id})
        print(f"[7] POST /api/conciliacao/reverter: status={r_rev.status_code}")
        assert r_rev.status_code == 200
        print(f"    Resultado reversão: {r_rev.json()}")

        print("\n=== TODOS OS ENDPOINTS FUNCIONARAM PERFEITAMENTE! ===")
    finally:
        web_app.DB_PATH = original_db
        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)

if __name__ == "__main__":
    test_api()

