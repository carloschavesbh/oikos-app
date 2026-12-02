with open('templates/conciliacao.html', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if 'DOMContentLoaded' in line or 'carregarVisaoAnual' in line:
            print(f"{i+1}: {line.strip()}")

