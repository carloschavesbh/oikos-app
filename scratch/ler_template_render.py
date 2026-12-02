with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(1153, 1830):
    if 'TemplateResponse' in lines[i] or 'render_template' in lines[i] or 'templates.' in lines[i]:
        print(f'{i+1}: {lines[i].strip()}')
        for k in range(max(1153, i-15), min(len(lines), i+15)):
            print(f'  {k+1}: {lines[k]}', end='')

