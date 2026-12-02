with open('templates/base.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

print(f"Total de linhas em base.html: {len(lines)}")
# Find occurrences of '<script'
for i, l in enumerate(lines):
    if '<script' in l:
        print(f"Linha {i+1}: {l.strip()[:80]}")
    if '</script>' in l:
        print(f"  Fim script linha {i+1}: {l.strip()}")

