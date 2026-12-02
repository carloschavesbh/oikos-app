import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS simulador_itens (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    descricao TEXT NOT NULL,
    valor_estimado REAL NOT NULL,
    tipo TEXT NOT NULL CHECK(tipo IN ('urgencia', 'necessidade', 'desejo')),
    solicitante TEXT DEFAULT 'Família',
    selecionado INTEGER DEFAULT 1,
    status TEXT DEFAULT 'rascunho' CHECK(status IN ('rascunho', 'aprovado', 'descartado')),
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS simulador_config (
    chave TEXT PRIMARY KEY,
    valor TEXT
);
""")

cur.execute("INSERT OR IGNORE INTO simulador_config (chave, valor) VALUES ('teto_orcamento', '1500.00')")
conn.commit()

cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE 'simulador%'")
print("Tables created:", cur.fetchall())

cur.execute("SELECT * FROM simulador_config")
print("Config:", cur.fetchall())

conn.close()

