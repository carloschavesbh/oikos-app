mp_csv = r"c:\Users\carlo\Downloads\extrato outubro Mercado Pago.csv"

with open(mp_csv, 'r', encoding='utf-8', errors='replace') as f:
    lines = [l.strip() for l in f if l.strip()]

print(f"Total de linhas preenchidas: {len(lines)}")
print("Cabeçalho 1:", lines[0])
print("Valores 1:", lines[1])
print("Cabeçalho 2:", lines[2])
print("Primeira transação:", lines[3])
print("Última transação:", lines[-1])

# Count credits and debits
credits = 0
debits = 0
tot_c = 0.0
tot_d = 0.0

for l in lines[3:]:
    parts = l.split(';')
    if len(parts) >= 4:
        val_str = parts[3].replace('.', '').replace(',', '.')
        try:
            v = float(val_str)
            if v > 0:
                credits += 1
                tot_c += v
            else:
                debits += 1
                tot_d += v
        except Exception:
            pass

print(f"\nResumo da leitura:")
print(f"  Créditos: {credits} linhas | Total: R$ {tot_c:,.2f}")
print(f"  Débitos:  {debits} linhas | Total: R$ {tot_d:,.2f}")
print(f"  Total transações: {credits + debits}")

