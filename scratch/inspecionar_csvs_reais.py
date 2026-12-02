import csv

mp_csv = r"c:\Users\carlo\Downloads\extrato outubro Mercado Pago.csv"
print("=== EXTRATO MERCADO PAGO CSV ===")
with open(mp_csv, 'r', encoding='utf-8', errors='replace') as f:
    lines = [f.readline() for _ in range(15)]
for l in lines:
    print(l.rstrip())

org_csv = r"c:\Users\carlo\Downloads\Organizacao-20261031-094754.csv"
print("\n=== ORGANIZZE CSV EXPORT ===")
with open(org_csv, 'r', encoding='utf-8', errors='replace') as f:
    lines = [f.readline() for _ in range(15)]
for l in lines:
    print(l.rstrip())

