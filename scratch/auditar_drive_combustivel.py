import sys
sys.path.insert(0, '.')
import sqlite3
import planejamento_anual_service

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='backslashreplace')

conn = sqlite3.connect('financas_remodelacao.db')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

print("==================================================")
print("1. HISTÓRICO DE RENDA DO DRIVE USADO NOS CENÁRIOS")
print("==================================================")
hist = planejamento_anual_service.analisar_historico_renda(conn, 2026, 11)
print("Aviso metodológico:", hist.get('aviso_metodologico'))

for m in hist.get('historico', []):
    print(f"Mês {m['mes_ano']}:")
    print(f"  Bruto Turnos: R$ {m.get('faturamento_bruto', 0):.2f}")
    print(f"  Combustível Turnos: R$ {m.get('combustivel_estimado', 0):.2f}")
    print(f"  Combustível Posto (Transações): R$ {m.get('combustivel_pago_posto', 0):.2f}")
    print(f"  Líquido/Margem Operacional: R$ {m.get('margem_operacional', 0):.2f}")
    print(f"  Renda Variável Usada para o Mês: R$ {m.get('renda_variavel_efetiva', 0):.2f}")

print("\n--- Estatísticas e Cenários Gerados ---")
for k, v in hist.get('cenarios', {}).items():
    print(f"Cenário '{k}':")
    print(f"  Tipo: {v.get('tipo')}")
    print(f"  Valor Final Renda Variável: R$ {v.get('valor_final', 0):.2f}")
    print(f"  Base Estatística: {v.get('metodo')}")

print("\n==================================================")
print("2. FLUXO DE CAIXA DOS TURNOS -> CONTAS -> DESPESAS")
print("==================================================")
print("A. Transações geradas a partir dos turnos:")
cur.execute("""
    SELECT id, data, tipo, descricao, categoria, valor, conta
    FROM transacoes
    WHERE descricao LIKE '%Turno%' OR categoria LIKE '%99%'
    ORDER BY data DESC LIMIT 10
""")
for r in cur.fetchall():
    print(dict(r))

print("\nB. Abastecimentos registrados (posto vs turnos):")
cur.execute("SELECT * FROM veiculo_abastecimentos ORDER BY data DESC LIMIT 5")
for r in cur.fetchall():
    print(dict(r))

print("\nC. Despesas de combustível em transacoes:")
cur.execute("""
    SELECT id, data, tipo, descricao, categoria, valor, pago, conta
    FROM transacoes
    WHERE categoria LIKE '%Combust%' OR descricao LIKE '%Abastecimento%' OR descricao LIKE '%Posto%'
    ORDER BY data DESC LIMIT 10
""")
for r in cur.fetchall():
    print(dict(r))

conn.close()

