import sys

sys.stdout.reconfigure(encoding='utf-8')
with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print("=== pagina_patrimonio ===")
for l in lines[5566:5585]:
    print(l, end='')

print("\n=== pagina_objetivos ===")
for l in lines[5684:5705]:
    print(l, end='')
