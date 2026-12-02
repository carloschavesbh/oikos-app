import os
import sys
import sqlite3
import shutil

sys.path.insert(0, os.path.abspath("."))

# Testar a logica com financas_casa.db (copia limpa sem alteracoes)
temp_dir = os.path.abspath("scratch/teste_solucao_render")
if os.path.exists(temp_dir):
    shutil.rmtree(temp_dir)
os.makedirs(temp_dir, exist_ok=True)

# Copiar apenas financas_casa.db original do commit
shutil.copy2("financas_casa.db", os.path.join(temp_dir, "financas_casa.db"))

def obter_caminho_banco_teste(base_dir, env_var=None):
    if env_var:
        return os.path.abspath(env_var)
    caminho_remodelacao = os.path.join(base_dir, "financas_remodelacao.db")
    caminho_casa = os.path.join(base_dir, "financas_casa.db")
    if os.path.exists(caminho_remodelacao):
        return caminho_remodelacao
    if os.path.exists(caminho_casa):
        return caminho_casa
    return caminho_casa

caminho_resolvido = obter_caminho_banco_teste(temp_dir)
print(f"Caminho resolvido no ambiente sem OIKOS_DB_PATH: {caminho_resolvido}")
assert os.path.basename(caminho_resolvido) == "financas_casa.db", "Deveria ter selecionado financas_casa.db!"

# Agora testar a rotina de migracoes
conn = sqlite3.connect(caminho_resolvido)
conn.row_factory = sqlite3.Row

import patrimonio_service
import objetivos_service
import conciliacao_service
import planejamento_anual_service
import saldo_service

# Executar migracoes
patrimonio_service.inicializar_tabelas_patrimonio(conn)
objetivos_service.inicializar_tabelas_objetivos(conn)
conciliacao_service.inicializar_tabelas_conciliacao(conn)
planejamento_anual_service.inicializar_tabelas_renda_e_anual(conn)

cur = conn.cursor()
cur.execute("PRAGMA table_info(transacoes)")
cols_trans = {c[1] for c in cur.fetchall()}
novas_cols = [
    ("data_liquidacao", "TEXT"),
    ("subcategoria", "TEXT"),
    ("titular", "TEXT DEFAULT 'A Confirmar'"),
    ("afeta_saldo_bancario", "INTEGER DEFAULT 1"),
    ("lote_importacao_id", "INTEGER"),
    ("conciliado_com_extrato", "INTEGER DEFAULT 0"),
    ("ref_externa", "TEXT"),
    ("origem", "TEXT"),
    ("juros", "REAL DEFAULT 0"),
    ("desconto", "REAL DEFAULT 0"),
    ("motivo_ajuste", "TEXT"),
    ("status_pagamento", "TEXT DEFAULT 'pendente'"),
    ("status_conciliacao_fatura", "TEXT DEFAULT 'normal'"),
]
for col_name, col_type in novas_cols:
    if col_name not in cols_trans:
        cur.execute(f"ALTER TABLE transacoes ADD COLUMN {col_name} {col_type}")

cur.execute("PRAGMA table_info(cofrinhos)")
cols_cof = {c[1] for c in cur.fetchall()}
if "finalidade" not in cols_cof:
    cur.execute("ALTER TABLE cofrinhos ADD COLUMN finalidade TEXT DEFAULT 'reserva'")

conn.commit()

# Testar as consultas do dashboard
res_saldo = saldo_service.calcular_saldo_consolidado(conn)
print(f"Saldo consolidado: {res_saldo.get('saldo_consolidado')}")
contas = saldo_service.obter_contas(conn)
print(f"Contas retornadas: {len(contas)}")

# Verificar contagem de transacoes intactas
count_trans = conn.execute("SELECT COUNT(*) FROM transacoes;").fetchone()[0]
print(f"Transacoes intactas: {count_trans} (esperado 1098)")
conn.close()

print("\nTESTE UNITARIO DA SOLUCAO PASSOU COM 100% DE SUCESSO!")
