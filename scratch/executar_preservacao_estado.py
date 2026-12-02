# -*- coding: utf-8 -*-
import os
import sys
import sqlite3
import datetime
import shutil
import subprocess

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
recovery_dir = os.path.abspath(f"C:/Users/carlo/Downloads/OIKOS_RECUPERACAO_PRE_REVERSAO_{timestamp}")
os.makedirs(recovery_dir, exist_ok=True)
db_dir = os.path.join(recovery_dir, "database")
os.makedirs(db_dir, exist_ok=True)
files_dir = os.path.join(recovery_dir, "arquivos_atuais")
os.makedirs(files_dir, exist_ok=True)

# 1. Identificar caminhos dos bancos
base_dir = os.path.abspath(".")
db_remodelacao = os.path.join(base_dir, "financas_remodelacao.db")
db_casa = os.path.join(base_dir, "financas_casa.db")

print(f"[RECOVERY] Criando pasta de recuperação em: {recovery_dir}")

# 2. Backup consistente via SQLite API
def backup_sqlite(source_path, dest_filename):
    if not os.path.exists(source_path):
        print(f"  [AVISO] Banco não encontrado: {source_path}")
        return None
    dest_path = os.path.join(db_dir, dest_filename)
    src_conn = sqlite3.connect(source_path)
    dst_conn = sqlite3.connect(dest_path)
    with dst_conn:
        src_conn.backup(dst_conn, pages=100)
    src_conn.close()
    dst_conn.close()
    size_mb = os.path.getsize(dest_path) / (1024 * 1024)
    print(f"  [OK BACKUP SQLITE] {source_path} -> {dest_path} ({size_mb:.2f} MB)")
    return dest_path

backup_sqlite(db_remodelacao, f"financas_remodelacao_backup_{timestamp}.db")
if os.path.exists(db_casa):
    backup_sqlite(db_casa, f"financas_casa_backup_{timestamp}.db")

# 3. Preservar cópia dos arquivos afetados
for rel_path in ["templates/base.html", "templates/index.html", "web_app.py"]:
    src = os.path.join(base_dir, rel_path)
    if os.path.exists(src):
        dst = os.path.join(files_dir, os.path.basename(rel_path))
        shutil.copy2(src, dst)
        print(f"  [OK COPIA ARQUIVO] {rel_path} -> {dst}")

# 4. Salvar git status, diff e log
def run_cmd(cmd, outfile):
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, encoding="utf-8", errors="replace")
    out_path = os.path.join(recovery_dir, outfile)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(res.stdout)
        if res.stderr:
            f.write("\n--- STDERR ---\n" + res.stderr)
    print(f"  [OK REGISTRO GIT] {outfile} gravado.")

run_cmd("git status", "git_status.txt")
run_cmd("git diff", "git_diff_working_tree.txt")
run_cmd("git diff HEAD~3..HEAD", "git_diff_fase1_commits.txt")
run_cmd("git log -n 20 --graph --oneline", "git_log.txt")
run_cmd("git reflog -n 20", "git_reflog.txt")

print("\nPreservação e backup consistente concluídos com êxito!")

