with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'def pagina_lancamentos' in l:
        for j in range(i, min(len(lines), i+120)):
            if 'TemplateResponse' in lines[j] or 'context' in lines[j] or 'render' in lines[j]:
                print(f'{j+1}: {lines[j]}', end='')

