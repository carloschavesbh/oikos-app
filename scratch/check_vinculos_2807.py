import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

tid = 2807
for table, col in [
    ('pagamentos_despesas', 'transacao_id'),
    ('planejamento_metas', 'transacao_alvo_id'),
    ('planejamento_prioridades_atrasados', 'transacao_id'),
    ('veiculo_abastecimentos', 'transacao_id'),
    ('planejamento_despesas_eventuais', 'transacao_id'),
    ('transacoes', 'renegociacao_origem_id'),
]:
    cur.execute(f"SELECT COUNT(*) FROM {table} WHERE {col} = ?", (tid,))
    cnt = cur.fetchone()[0]
    print(f"{table}.{col}: {cnt} registros vinculados ao id {tid}")

conn.close()

