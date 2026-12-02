import sys
sys.path.insert(0, '.')
import sqlite3
import datetime
import calendar
import saldo_service

conn = sqlite3.connect('financas_remodelacao.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("==================================================")
print("1. INVESTIGAÇÃO MARCO 99 E PRODUÇÃO 99")
print("==================================================")
cur.execute("SELECT name FROM sqlite_master WHERE type='table' AND name LIKE '%marco%'")
print("Tabelas de marco:", [r[0] for r in cur.fetchall()])

for tbl in ['marcos_producao_99', 'marco_producao_99']:
    try:
        cur.execute(f"SELECT * FROM {tbl}")
        rows = [dict(r) for r in cur.fetchall()]
        print(f"Linhas em {tbl}:")
        for r in rows:
            print(r)
    except Exception as e:
        print(f"Erro em {tbl}: {e}")

marco_ativo = saldo_service.obter_marco_producao_99(conn)
print("\nMarco Ativo retornado por saldo_service.obter_marco_producao_99:")
print(marco_ativo)

prod_99 = saldo_service.obter_producao_consolidada_99(conn)
print("\nProducao consolidada 99 retornada por saldo_service.obter_producao_consolidada_99:")
for k, v in prod_99.items():
    print(f"  {k}: {v}")

print("\nTurnos em novembro/2026:")
cur.execute("SELECT * FROM turnos WHERE data >= '2026-11-01' AND data <= '2026-11-30'")
turnos_nov = [dict(r) for r in cur.fetchall()]
print(f"Quantidade de turnos em nov/2026: {len(turnos_nov)}")
for t in turnos_nov:
    print(t)

print("\nTurnos em outubro/2026 (ultimos 5):")
cur.execute("SELECT * FROM turnos WHERE data >= '2026-10-01' AND data <= '2026-10-31' ORDER BY data DESC LIMIT 5")
for t in cur.fetchall():
    print(dict(t))

print("\n==================================================")
print("2. INVESTIGAÇÃO RECEITAS FERNANDA E TODAS AS RECEITAS")
print("==================================================")
cur.execute("""
    SELECT id, data, tipo, descricao, categoria, valor, pago, conta, titular
    FROM transacoes
    WHERE tipo = 'receita' AND (descricao LIKE '%Fernanda%' OR categoria LIKE '%Fernanda%')
    ORDER BY data DESC
""")
recs_fernanda = [dict(r) for r in cur.fetchall()]
print(f"Total receitas Fernanda cadastradas: {len(recs_fernanda)}")
for rf in recs_fernanda:
    print(rf)

print("\nTodas as receitas de novembro/2026:")
cur.execute("""
    SELECT id, data, tipo, descricao, categoria, valor, pago, conta, titular
    FROM transacoes
    WHERE tipo = 'receita' AND data >= '2026-11-01' AND data <= '2026-11-30'
""")
recs_nov = [dict(r) for r in cur.fetchall()]
print(f"Total receitas em nov/2026: {len(recs_nov)}")
for rn in recs_nov:
    print(rn)

print("\nTodas as receitas de outubro/2026:")
cur.execute("""
    SELECT id, data, tipo, descricao, categoria, valor, pago, conta, titular
    FROM transacoes
    WHERE tipo = 'receita' AND data >= '2026-10-01' AND data <= '2026-10-31'
    ORDER BY data DESC
""")
recs_out = [dict(r) for r in cur.fetchall()]
print(f"Total receitas em out/2026: {len(recs_out)}")
for ro in recs_out:
    print(ro)

conn.close()
