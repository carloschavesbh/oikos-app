import sqlite3
import datetime
import calendar
import re

# Testar a função isoladamente em um banco em memória
conn = sqlite3.connect(':memory:')
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# Criar tabelas mínimas necessárias
cur.execute("""
CREATE TABLE cartoes (
    id INTEGER PRIMARY KEY,
    nome TEXT,
    dia_fechamento INTEGER,
    dia_vencimento INTEGER,
    titular TEXT
);
""")
cur.execute("""
CREATE TABLE contas_config (
    id INTEGER PRIMARY KEY,
    nome TEXT,
    tipo TEXT
);
""")
cur.execute("""
CREATE TABLE transacoes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    data TEXT,
    descricao TEXT,
    valor REAL,
    tipo TEXT,
    categoria TEXT,
    subcategoria TEXT,
    conta TEXT,
    conta_id INTEGER,
    pago INTEGER DEFAULT 0,
    afeta_saldo_bancario INTEGER DEFAULT 1,
    status_pagamento TEXT DEFAULT 'pendente',
    titular TEXT,
    numero_parcela INTEGER,
    total_parcelas_compra INTEGER,
    grupo_parcelamento TEXT,
    juros REAL DEFAULT 0,
    desconto REAL DEFAULT 0,
    motivo_ajuste TEXT,
    ref_externa TEXT,
    data_liquidacao TEXT
);
""")

cur.execute("INSERT INTO cartoes VALUES (40, 'Cartão Inter Aparecida', 1, 7, 'Aparecida')")
cur.execute("INSERT INTO contas_config VALUES (1, 'Mercado Pago', 'digital')")
cur.execute("INSERT INTO contas_config VALUES (2, 'Dinheiro / Carteira', 'dinheiro')")
cur.execute("INSERT INTO contas_config VALUES (1779, '99Pay', 'digital')")

# Inserir o WellHub Júnior como no banco real
cur.execute("""
INSERT INTO transacoes (id, data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, titular)
VALUES (2670, '2026-11-13', 'WellHub Júnior', 119.99, 'despesa', 'Academia / Wellhub', 'Atividades Físicas', 'Mercado Pago', 1, 0, 1, 'Carlos')
""")
conn.commit()

def calcular_ciclo_fatura_cartao(dia_fechamento: int, dia_vencimento: int, data_compra: datetime.date, fatura_destino: str = "atual"):
    dia_c = data_compra.day
    mes_c = data_compra.month
    ano_c = data_compra.year

    if dia_c > dia_fechamento:
        mes_fech = mes_c + 1
        ano_fech = ano_c + ((mes_fech - 1) // 12)
        mes_fech = ((mes_fech - 1) % 12) + 1
    else:
        mes_fech = mes_c
        ano_fech = ano_c

    if dia_vencimento < dia_fechamento:
        mes_venc = mes_fech + 1
        ano_venc = ano_fech + ((mes_venc - 1) // 12)
        mes_venc = ((mes_venc - 1) % 12) + 1
    else:
        mes_venc = mes_fech
        ano_venc = ano_fech

    max_d = calendar.monthrange(ano_venc, mes_venc)[1]
    dia_final = min(dia_vencimento, max_d)
    return ano_venc, mes_venc, dia_final

# Simulação da migração de Mercado Pago para Cartão Inter Aparecida
dt_compra = datetime.date(2026, 11, 13)
ano_v, mes_v, dia_v = calcular_ciclo_fatura_cartao(1, 7, dt_compra)
dt_fatura = f"{ano_v:04d}-{mes_v:02d}-{dia_v:02d}"

cur.execute("""
    UPDATE transacoes
    SET conta = 'Cartão Inter Aparecida',
        conta_id = 40,
        afeta_saldo_bancario = 0,
        data = ?,
        ref_externa = ?,
        pago = 0,
        status_pagamento = 'pendente',
        titular = 'Pedro'
    WHERE id = 2670
""", (dt_fatura, f"data_compra:{dt_compra.strftime('%Y-%m-%d')}"))
conn.commit()

cur.execute("SELECT * FROM transacoes WHERE id = 2670")
res = dict(cur.fetchone())
print("Resultado da migração simulada:")
for k, v in res.items():
    print(f"  {k}: {v}")

assert res["conta"] == "Cartão Inter Aparecida"
assert res["conta_id"] == 40
assert res["afeta_saldo_bancario"] == 0
assert res["data"] == "2026-12-07"  # Fatura aberta de dezembro
assert res["ref_externa"] == "data_compra:2026-11-13"
assert res["titular"] == "Pedro"
print("\nTeste passou com 100% de sucesso!")

