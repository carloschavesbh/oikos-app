import sys, re

with open('templates/index.html', 'r', encoding='utf-8') as f:
    content = f.read()

classes = re.findall(r'class="([^"]+)"', content)

dark_only_text = set()
for c in classes:
    tokens = c.split()
    has_light_text = any(t in ['text-white', 'text-slate-100', 'text-slate-200', 'text-slate-300', 'text-slate-400'] for t in tokens)
    has_dark_mode_prefix = any(t.startswith('dark:text-') for t in tokens)
    has_light_mode_color = any(t in ['text-slate-900', 'text-slate-800', 'text-slate-700', 'text-slate-600', 'text-slate-500'] for t in tokens)
    if has_light_text and not has_dark_mode_prefix and not has_light_mode_color:
        dark_only_text.add(c)

print(f"Total de classes com texto claro fixo (sem dark:text-...): {len(dark_only_text)}")
for dot in sorted(list(dark_only_text))[:25]:
    print("  ->", dot)
