with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if 'pagarFaturaCartao' in line:
            print(f"{i+1}: {line.strip()}")

