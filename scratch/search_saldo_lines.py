import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('saldo_service.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'def registrar_pagamento' in l:
        print(''.join(lines[i+80:i+120]))
        break

