import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()

c.execute("PRAGMA table_info(grupos_categoria)")
cols = [r[1] for r in c.fetchall()]
if 'cor' not in cols:
    c.execute("ALTER TABLE grupos_categoria ADD COLUMN cor TEXT DEFAULT '#10b981'")
    conn.commit()
    print("Coluna 'cor' adicionada a grupos_categoria com sucesso!")
else:
    print("Coluna 'cor' ja existe em grupos_categoria.")

# Atualizar cores padrão para as categorias existentes
cores_padrao = {
    'Habitação': '#3b82f6',       # Azul
    'Alimentação': '#f59e0b',     # Âmbar/Laranja
    'Saúde': '#ef4444',           # Vermelho
    'Educação': '#8b5cf6',        # Roxo
    'Dívidas': '#dc2626',         # Vermelho escuro
    'Lazer': '#ec4899',           # Rosa
    'Eventual': '#64748b',        # Slate
    'Chaves Transportes': '#eab308', # Amarelo Táxi
    'Transporte Pessoal': '#06b6d4', # Ciano
    'Pedro': '#0ea5e9',           # Azul celeste
    'Pessoal — Carlos': '#10b981',# Esmeralda
    'Pessoal — Fernanda': '#f43f5e', # Rose
    'Dízimos e Doações': '#a855f7', # Violeta
    'Investimentos': '#14b8a6',   # Teal
    'Receitas Fixas': '#10b981',  # Esmeralda
    'Receitas Variáveis': '#059669' # Esmeralda escuro
}

for cat_nome, cor_hex in cores_padrao.items():
    c.execute("UPDATE grupos_categoria SET cor = ? WHERE nome = ? AND (cor IS NULL OR cor = '#10b981')", (cor_hex, cat_nome))

conn.commit()
print("Cores padrão aplicadas!")
conn.close()

