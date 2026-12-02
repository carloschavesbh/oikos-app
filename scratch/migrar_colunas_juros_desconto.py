import sqlite3
from web_app import obter_caminho_banco

conn = sqlite3.connect(obter_caminho_banco())
cur = conn.cursor()

def adicionar_coluna_se_nao_existir(tabela, coluna, tipo_def):
    cur.execute(f"PRAGMA table_info({tabela})")
    cols = [r[1] for r in cur.fetchall()]
    if coluna not in cols:
        print(f"Adicionando {coluna} na tabela {tabela}...")
        cur.execute(f"ALTER TABLE {tabela} ADD COLUMN {coluna} {tipo_def}")
        print(f"[OK] Coluna {coluna} adicionada em {tabela}.")
    else:
        print(f"[INFO] Coluna {coluna} ja existe em {tabela}.")

# 1. transacoes
adicionar_coluna_se_nao_existir("transacoes", "juros", "REAL DEFAULT 0.0")
adicionar_coluna_se_nao_existir("transacoes", "desconto", "REAL DEFAULT 0.0")
adicionar_coluna_se_nao_existir("transacoes", "valor_pago", "REAL DEFAULT NULL")

# 2. pagaleve_compras
adicionar_coluna_se_nao_existir("pagaleve_compras", "juros", "REAL DEFAULT 0.0")
adicionar_coluna_se_nao_existir("pagaleve_compras", "desconto", "REAL DEFAULT 0.0")
adicionar_coluna_se_nao_existir("pagaleve_compras", "valor_pago", "REAL DEFAULT NULL")

conn.commit()
conn.close()
print("Migração de colunas concluída com sucesso!")

