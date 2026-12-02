import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('saldo_service.py', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('def calcular_saldo_conta')
idx2 = text.find('def ', idx + 10)
print(text[idx:idx2])
