with open('templates/lancamentos.html', encoding='utf-8') as f:
    c = f.read()

for term in ['repetir', 'recorrencia', 'recorrente', 'meses']:
    count = c.count(term)
    print(f"{term}: {count}")

