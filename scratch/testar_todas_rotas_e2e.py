import os
import sys
import sqlite3
import shutil

sys.path.insert(0, os.path.abspath("."))

from fastapi.testclient import TestClient

# Criar diretorio de simulacao do Render
sim_dir = os.path.abspath("scratch/teste_e2e_render")
if os.path.exists(sim_dir):
    shutil.rmtree(sim_dir)
os.makedirs(sim_dir, exist_ok=True)

shutil.copy2("financas_casa.db", os.path.join(sim_dir, "financas_casa.db"))

# Garantir que nao ha OIKOS_DB_PATH
os.environ["OIKOS_DB_PATH"] = os.path.join(sim_dir, "financas_casa.db")

import web_app

# Garantir inicializacao do esquema
conn = web_app.conectar_db()
import patrimonio_service, objetivos_service, conciliacao_service, planejamento_anual_service
patrimonio_service.inicializar_tabelas_patrimonio(conn)
objetivos_service.inicializar_tabelas_objetivos(conn)
conciliacao_service.inicializar_tabelas_conciliacao(conn)
planejamento_anual_service.inicializar_tabelas_renda_e_anual(conn)
conn.close()

client = TestClient(web_app.app)

rotas = [
    ("/", "Visão Geral"),
    ("/lancamentos", "Lançamentos"),
    ("/contas", "Contas"),
    ("/planejamento", "Planejamento"),
    ("/patrimonio", "Patrimônio"),
    ("/bens", "Bens"),
    ("/objetivos", "Objetivos"),
    ("/conciliacao", "Conciliação"),
    ("/motorista", "Motorista"),
    ("/cartoes", "Cartões"),
    ("/pagaleve", "Paga Leve"),
]

print("=== TESTANDO TODAS AS ABAS NO BANCO FINANCAS_CASA.DB MIGRAD0 ===")
todas_ok = True
for r, nome in rotas:
    try:
        resp = client.get(r)
        if resp.status_code == 200:
            print(f"[OK 200] {nome:15} -> {r}")
        else:
            print(f"[FALHA {resp.status_code}] {nome:15} -> {r}")
            todas_ok = False
    except Exception as e:
        print(f"[EXCECAO] {nome:15} -> {r}: {e}")
        todas_ok = False

if todas_ok:
    print("\nTODAS AS ROTAS CARREGARAM COM STATUS 200 COM SUCESSO!")
else:
    print("\nATENCAO: Alguma rota falhou!")

