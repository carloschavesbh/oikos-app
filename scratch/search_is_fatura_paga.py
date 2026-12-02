with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if 'is_fatura_paga' in line:
            print(f"{i+1}: {line.strip()}")

