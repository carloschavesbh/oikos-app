import os
import sys
import shutil
import subprocess
import sqlite3

clean_dir = os.path.abspath("scratch/simulacao_render_clean_v2")
if os.path.exists(clean_dir):
    shutil.rmtree(clean_dir)
os.makedirs(clean_dir, exist_ok=True)

# Copiar arquivos do projeto simulando exatamente o checkout limpo do git
# Vamos copiar web_app.py atualizado, app.py, servicos, templates e static, e apenas financas_casa.db (sem financas_remodelacao.db)
for item in ["web_app.py", "app.py", "saldo_service.py", "planejamento_service.py", 
             "planejamento_anual_service.py", "patrimonio_service.py", "objetivos_service.py", 
             "conciliacao_service.py", "gerenciador_financeiro.py", "cadastrar_claro_carlos.py", 
             "importar_historico_2026.py", "financas_casa.db", "requirements.txt"]:
    src = os.path.join(".", item)
    if os.path.exists(src):
        shutil.copy2(src, os.path.join(clean_dir, item))

shutil.copytree("templates", os.path.join(clean_dir, "templates"))
shutil.copytree("static", os.path.join(clean_dir, "static"))
if os.path.exists("Imagem"):
    shutil.copytree("Imagem", os.path.join(clean_dir, "Imagem"))

print("1. Clone limpo preparado.")
print(f"   financas_remodelacao.db existe no clone? {os.path.exists(os.path.join(clean_dir, 'financas_remodelacao.db'))}")
print(f"   financas_casa.db existe no clone? {os.path.exists(os.path.join(clean_dir, 'financas_casa.db'))}")

# Certificar que OIKOS_DB_PATH nao existe no ambiente
os.environ.pop("OIKOS_DB_PATH", None)

# Inserir clean_dir no topo do sys.path
sys.path.insert(0, clean_dir)

import web_app
print(f"\n2. DB_PATH resolvido pelo web_app sem OIKOS_DB_PATH: {web_app.DB_PATH}")
assert os.path.basename(web_app.DB_PATH) == "financas_casa.db"

# Disparar startup event
import asyncio
asyncio.run(web_app.startup_event())
print("3. Evento de startup executado com sucesso e migracoes aplicadas!")

from fastapi.testclient import TestClient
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

print("\n4. Testando todas as rotas no clone limpo...")
todas_ok = True
for r, nome in rotas:
    resp = client.get(r)
    if resp.status_code == 200:
        print(f"   [OK 200] {nome:15} -> {r}")
    else:
        print(f"   [FALHA {resp.status_code}] {nome:15} -> {r}")
        todas_ok = False

# Verificar banco e contagem de dados
conn = sqlite3.connect(web_app.DB_PATH)
tables = [row[0] for row in conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;").fetchall()]
trans_count = conn.execute("SELECT COUNT(*) FROM transacoes;").fetchone()[0]
contas_count = conn.execute("SELECT COUNT(*) FROM contas_config;").fetchone()[0]
conn.close()

print(f"\n5. Dados no banco do Render ({os.path.basename(web_app.DB_PATH)}):")
print(f"   Total de tabelas prontas: {len(tables)} (inclui contas_config: {'contas_config' in tables})")
print(f"   Total de transacoes historicas reais preservadas: {trans_count}")
print(f"   Total de contas configuradas: {contas_count}")

assert todas_ok, "Alguma rota falhou!"
assert trans_count == 1098, f"Esperado 1098 transacoes, obteve {trans_count}"
print("\n=== VALIDACAO DO AMBIENTE RENDER CONCLUIDA COM 100% DE EXITO! ===")

