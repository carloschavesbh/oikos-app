import sqlite3, sys
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('financas_remodelacao.db')
c = conn.cursor()
c.execute("""
    SELECT strftime('%Y-%m', data) as mes_ano, count(*), sum(valor), sum(pago)
    FROM transacoes 
    WHERE conta_id = 40 OR conta = 'Cartão Inter Aparecida' OR descricao LIKE '%Inter Aparecida%'
    GROUP BY strftime('%Y-%m', data)
    ORDER BY mes_ano DESC
""")
print("Card items in DB:")
for r in c.fetchall():
    print(r)

# Let's check in the backup pre-ciclo:
conn_bkp = sqlite3.connect(r'C:\Users\carlo\Downloads\OIKOS_BACKUP_VERSAO_PESSOAL_ATUAL_20261103\financas_remodelacao_backup_pre_ciclo_faturas_20261106_112754.db')
c_bkp = conn_bkp.cursor()
c_bkp.execute("""
    SELECT strftime('%Y-%m', data) as mes_ano, count(*), sum(valor), sum(pago)
    FROM transacoes 
    WHERE conta_id = 40 OR conta = 'Cartão Inter Aparecida' OR descricao LIKE '%Inter Aparecida%'
    GROUP BY strftime('%Y-%m', data)
    ORDER BY mes_ano DESC
""")
print("\nCard items in Backup:")
for r in c_bkp.fetchall():
    print(r)

