import os
import sys
BASE_DIR = r"c:\Users\carlo\Downloads\Gerenciador financeiro"
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import web_app
from fastapi.testclient import TestClient

client = TestClient(web_app.app)

# Testar rota raiz /
resp = client.get("/")
assert resp.status_code == 200, f"Erro /: {resp.status_code}"
print("[OK] Rota / retornou status 200")

# Testar se os dados do dashboard possuem os novos campos
d = web_app.coletar_dados_dashboard()
assert "curva_saldo" in d, "curva_saldo ausente"
assert "gastos_categoria" in d, "gastos_categoria ausente"
assert "detalhes_entradas" in d, "detalhes_entradas ausente"
assert "pagaleve_resumo" in d, "pagaleve_resumo ausente"
print("[OK] coletar_dados_dashboard() contém todas as novas métricas estruturadas:")
print("  - curva_saldo:", len(d["curva_saldo"]["pontos"]), "pontos")
print("  - gastos_categoria pagas:", d["gastos_categoria"]["pagas"]["total"], "todas:", d["gastos_categoria"]["todas"]["total"])
print("  - detalhes_entradas:", d["detalhes_entradas"]["total_recebido"])
print("  - pagaleve_resumo:", d["pagaleve_resumo"])

# Testar rota listar recorrencias
resp_rec = client.get("/api/recorrencias/listar")
assert resp_rec.status_code == 200, f"Erro /api/recorrencias/listar: {resp_rec.status_code}"
print("[OK] /api/recorrencias/listar funcionando!")

print("\n=== BACKEND VALIDADO COM 100% DE SUCESSO! ===")

