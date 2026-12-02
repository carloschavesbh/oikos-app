import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

for periodo in ['2026-11', '2026-12']:
    cur.execute('''
        SELECT id, data, descricao, valor, categoria, pago
        FROM transacoes
        WHERE tipo = 'despesa'
          AND strftime('%Y-%m', data) = ?
          AND (conta LIKE '%Inter Aparecida%' OR descricao LIKE '%Inter Aparecida%')
    ''', (periodo,))
    rows = cur.fetchall()
    print(f'=== PERÍODO {periodo} ({len(rows)} itens) ===')
    tot = sum(r[3] for r in rows)
    for r in rows:
        print(f'  {r[1]} | {r[2][:30]:30} | R$ {r[3]:8.2f} | {r[4]} | pago={r[5]}')
    print(f'TOTAL: R$ {tot:.2f}\n')

