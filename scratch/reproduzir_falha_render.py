import os
import sys
import shutil
import subprocess
import sqlite3

# Simular ambiente do Render em pasta temporaria limpa
temp_render_dir = os.path.abspath("scratch/simulacao_render_clean")
if os.path.exists(temp_render_dir):
    shutil.rmtree(temp_render_dir)
os.makedirs(temp_render_dir, exist_ok=True)

print("1. Extraindo apenas arquivos trackeados no Git para simular o Render...")
# Usar git archive para extrair exatamente o que o Render recebe do GitHub
tar_file = os.path.join(temp_render_dir, "repo.tar")
subprocess.run(["git", "archive", "--format=tar", "HEAD", "-o", tar_file], check=True)

import tarfile
with tarfile.open(tar_file) as tar:
    tar.extractall(path=temp_render_dir)
os.remove(tar_file)

print("2. Arquivos extraidos no ambiente limpo:")
dbs_in_render = [f for f in os.listdir(temp_render_dir) if f.endswith('.db')]
print("   Bancos presentes no clone limpo:", dbs_in_render)
print("   financas_remodelacao.db presente?", os.path.exists(os.path.join(temp_render_dir, "financas_remodelacao.db")))
print("   financas_casa.db presente?", os.path.exists(os.path.join(temp_render_dir, "financas_casa.db")))

# Simular inicializacao do web_app sem OIKOS_DB_PATH
os.environ.pop("OIKOS_DB_PATH", None)
sys.path.insert(0, temp_render_dir)

# Testar o que o codigo atual faz
print("\n3. Testando comportamento do codigo atual no ambiente limpo...")
try:
    import web_app
    print(f"   web_app.DB_PATH resolvido para: {web_app.DB_PATH}")
    print(f"   O arquivo resolvido existe antes do connect? {os.path.exists(web_app.DB_PATH)}")
    
    # Simular rota da home (onde deu o erro)
    conn = web_app.conectar_db()
    print(f"   Apos conectar, o arquivo existe? {os.path.exists(web_app.DB_PATH)}")
    print(f"   Tamanho do banco conectado: {os.path.getsize(web_app.DB_PATH)} bytes")
    
    import saldo_service
    dados_dashboard = web_app.coletar_dados_dashboard("2026-11", conn)
    print("   Sucesso ao coletar dados dashboard!")
except Exception as e:
    import traceback
    print("   ERRO REPRODUZIDO COM SUCESSO:")
    traceback.print_exc()

