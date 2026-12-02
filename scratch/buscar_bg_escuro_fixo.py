import re

with open('templates/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

classes = re.findall(r'class="([^"]+)"', text)
hardcoded_dark_bg = []
for c in classes:
    tokens = c.split()
    dark_bgs = [t for t in tokens if t in ['bg-slate-800', 'bg-slate-900', 'bg-slate-950', 'bg-slate-700'] and not t.startswith('dark:')]
    if dark_bgs:
        hardcoded_dark_bg.append(c)

print(f"Total de classes com background escuro sem classe light: {len(hardcoded_dark_bg)}")
for h in hardcoded_dark_bg:
    print("  ->", h)

