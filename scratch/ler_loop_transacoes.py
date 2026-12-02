with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(260, 400):
    if '{% for' in lines[i] or '{% if' in lines[i] or 'linha-transacao' in lines[i]:
        print(f'{i+1}: {lines[i].strip()[:90]}')

