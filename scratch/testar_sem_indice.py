import sqlite3
from conciliacao_service import parse_csv_mercado_pago, sugerir_classificacao_e_matching
from scratch.importar_extrato_mp import CSV_TEXTO

conn = sqlite3.connect("scratch/copia_teste_mp.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()
cur.execute("DROP INDEX IF EXISTS idx_transacoes_id_externo_unico")
conn.commit()

itens = parse_csv_mercado_pago(CSV_TEXTO)["transacoes"]
cur.execute(
    "SELECT id, data, descricao, valor, tipo, categoria, subcategoria, conta, pago, status_pagamento, id_externo "
    "FROM transacoes WHERE conta_id = 1 AND data BETWEEN '2026-11-27' AND '2026-12-08'"
)
tx_db = [dict(r) for r in cur.fetchall()]
novos = [it for it in itens if sugerir_classificacao_e_matching(it, tx_db, [])["acao_sugerida"] != "ignorar"]
print(f"Sem indice - novos na 2a passada: {len(novos)}")
conn.close()
