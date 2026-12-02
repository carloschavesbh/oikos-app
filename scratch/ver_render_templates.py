with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'TemplateResponse' in l or 'templates/' in l or 'render_template' in l:
        print(f"{i+1}: {l.strip()}")

