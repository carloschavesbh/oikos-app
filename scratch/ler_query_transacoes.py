with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(1500, 1610):
    if 'transacoes =' in lines[i] or 'transacoes.append' in lines[i] or 'SELECT' in lines[i]:
        print(f'{i+1}: {lines[i]}', end='')

