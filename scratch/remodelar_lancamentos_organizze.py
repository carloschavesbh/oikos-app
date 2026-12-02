import sys
sys.stdout.reconfigure(encoding='utf-8')

# Vamos ler o arquivo templates/lancamentos.html original
with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    content = f.read()

print("Lancamentos.html lido. Tamanho:", len(content))

