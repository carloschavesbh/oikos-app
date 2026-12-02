import csv
import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()
cur.execute('SELECT id, data, descricao, valor, tipo, categoria FROM transacoes WHERE data >= "2026-10-01" AND data <= "2026-10-31"')
db_txs = cur.fetchall()

with open(r'c:\Users\carlo\Downloads\extrato outubro Mercado Pago.csv', mode='r', encoding='utf-8') as f:
    linhas = [l.strip() for l in f if l.strip()]

# Pula bloco 1 e cabeçalho
tx_linhas = linhas[3:]
reader = csv.reader(tx_linhas, delimiter=';')
csv_header = next(reader)

matches = []
sem_match = []

for row in reader:
    if len(row) < 5:
        continue
    dt_raw = row[0]  # DD-MM-YYYY
    # Converter para YYYY-MM-DD
    partes = dt_raw.split('-')
    if len(partes) == 3:
        dt = f"{partes[2]}-{partes[1]}-{partes[0]}"
    else:
        dt = dt_raw
    desc = row[1]
    ref_id = row[2]
    val_raw = row[3].replace('.', '').replace(',', '.')
    val = float(val_raw)
    tipo = 'receita' if val > 0 else 'despesa'
    val_abs = abs(val)

    # Busca match em db_txs por valor exato e tipo
    matched = None
    for tid, tdt, tdesc, tval, ttipo, tcat in db_txs:
        if ttipo == tipo and abs(tval - val_abs) < 0.01:
            # verifica data próxima (+- 3 dias)
            # calcular diferença em dias
            # strings YYYY-MM-DD
            d1 = int(dt.replace('-', ''))
            d2 = int(tdt.replace('-', ''))
            if abs(d1 - d2) <= 3:
                matched = (tid, tdt, tdesc, tval, tcat)
                break

    if matched:
        matches.append((dt, desc, val_abs, matched))
    else:
        sem_match.append((dt, desc, val_abs, tipo, ref_id))

print(f"Total CSV analisadas: {len(matches) + len(sem_match)}")
print(f"Com correspondência no banco existente: {len(matches)}")
print(f"Sem correspondência no banco (novas/a conciliar): {len(sem_match)}")

print("\n--- Exemplos de Correspondência Encontrada ---")
for m in matches[:10]:
    print(f"CSV: {m[0]} | {m[1][:30]:<30} | R$ {m[2]:>8.2f} ===> DB [{m[3][0]}]: {m[3][1]} | {m[3][2][:30]:<30} (R$ {m[3][3]:.2f})")

print("\n--- Exemplos Sem Correspondência (Novos Lançamentos do Extrato) ---")
for sm in sem_match[:10]:
    print(f"CSV: {sm[0]} | {sm[1][:35]:<35} | R$ {sm[2]:>8.2f} ({sm[3]}) | Ref: {sm[4]}")
