with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

p_start = -1
for i, l in enumerate(lines):
    if 'def pagina_lancamentos' in l:
        p_start = i
        break

if p_start != -1:
    for j in range(p_start, min(len(lines), p_start+300)):
        if 'templates.TemplateResponse' in lines[j] or 'return templates' in lines[j]:
            print(f'TemplateResponse na linha {j+1}:')
            for k in range(max(p_start, j-40), min(len(lines), j+20)):
                print(f'{k+1}: {lines[k]}', end='')
            break

