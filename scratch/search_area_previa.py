with open('templates/conciliacao.html', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if 'area-previa' in line or 'tabela-itens-previa' in line:
            print(f"{i+1}: {line.strip()}")

