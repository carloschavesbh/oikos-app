import re

with open('templates/index.html', 'r', encoding='utf-8') as f:
    idx = f.read()

print('Tamanho index.html:', len(idx))
print('Linhas:', len(idx.splitlines()))

# Let's check card classes in index.html
bg_classes = re.findall(r'class="[^"]*bg-slate-\d+[^"]*"', idx)
print('Total ocorrências bg-slate em index.html:', len(bg_classes))
for c in bg_classes[:10]:
    print('  ', c[:80])

# Check for dark: classes
dark_classes = re.findall(r'dark:[a-zA-Z0-9_-]+', idx)
print('Total ocorrências dark: em index.html:', len(dark_classes))

# Check for R$ R$ occurrences
rs_rs = re.findall(r'R\$\s*R\$', idx)
print('Total ocorrências R$ R$ no texto bruto de index.html:', len(rs_rs))

