import sys
sys.path.insert(0, '.')
import sqlite3

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')

conn = sqlite3.connect('financas_remodelacao.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

hoje_str = '2026-11-02'

print("==================================================")
print("1. CONTAS ATRASADAS (VENCIDAS ANTES DE HOJE)")
print("==================================================")
cur.execute("""
    SELECT id, data, descricao, categoria, valor, pago, conta, titular
    FROM transacoes
    WHERE tipo = 'despesa' AND (pago = 0 OR pago IS NULL) AND data < ?
    ORDER BY data ASC, id ASC
""", (hoje_str,))
atrasadas = [dict(r) for r in cur.fetchall()]
tot_atrasadas = sum(r['valor'] for r in atrasadas)
print(f"Total atrasadas: {len(atrasadas)} contas | Soma: R$ {tot_atrasadas:.2f}")
for a in atrasadas:
    print(f"  ID {a['id']}: Data {a['data']} | {a['descricao']} ({a['categoria']}) | R$ {a['valor']:.2f} | Pago={a['pago']}")

print("\n==================================================")
print("2. DESPESAS DE NOVEMBRO/2026 (01/11/2026 a 30/11/2026)")
print("==================================================")
cur.execute("""
    SELECT id, data, descricao, categoria, valor, pago, conta, titular
    FROM transacoes
    WHERE tipo = 'despesa' AND data >= '2026-11-01' AND data <= '2026-11-30'
    ORDER BY data ASC, id ASC
""",)
desp_nov = [dict(r) for r in cur.fetchall()]
tot_desp_nov = sum(r['valor'] for r in desp_nov)
tot_desp_nov_pagas = sum(r['valor'] for r in desp_nov if r['pago'] == 1)
tot_desp_nov_pend = sum(r['valor'] for r in desp_nov if r['pago'] != 1)

print(f"Total despesas nov/2026: {len(desp_nov)} | Total: R$ {tot_desp_nov:.2f} (Pagas: R$ {tot_desp_nov_pagas:.2f} | Pendentes: R$ {tot_desp_nov_pend:.2f})")
for d in desp_nov:
    print(f"  ID {d['id']}: Data {d['data']} | {d['descricao']} ({d['categoria']}) | R$ {d['valor']:.2f} | Pago={d['pago']}")

print("\n==================================================")
print("3. SOBREPOSIÇÃO ENTRE ATRASADAS E DESPESAS DE NOVEMBRO")
print("==================================================")
ids_atrasadas = set(a['id'] for a in atrasadas)
ids_nov = set(d['id'] for d in desp_nov)
sobreposicao = ids_atrasadas.intersection(ids_nov)
print(f"IDs em comum (atrasadas E novembro): {sobreposicao}")
for sob_id in sobreposicao:
    reg = next(d for d in desp_nov if d['id'] == sob_id)
    print("  Sobreposto:", reg)

conn.close()

