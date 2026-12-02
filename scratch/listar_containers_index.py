import re

with open('templates/index.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if '<section' in l or '<div class="bg-' in l or '<div class="rounded' in l:
        print(f"{i+1}: {l.strip()[:100]}")

