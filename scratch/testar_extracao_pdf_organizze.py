import sys, os
sys.path.insert(0, os.path.abspath('.'))

import importar_historico_2026 as imp

org_regs, rodapes = imp.extrair_pdfs_oficiais_organizze()
print(f"Total lido dos PDFs: {len(org_regs)}")

import collections
by_month = collections.defaultdict(list)
for r in org_regs:
    m = r["data"][:7]
    by_month[m].append(r)

print("\nTransações extraídas por mês dos PDFs:")
for m in sorted(by_month.keys()):
    print(f"  {m}: {len(by_month[m])} transações | Rodapé Organizze: {rodapes.get(m)}")
