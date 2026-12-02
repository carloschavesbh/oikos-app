with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

import re
matches = re.findall(r'.{0,50}(?:tailwindcss|toggleTheme|darkMode|dark:|theme).{0,50}', text)
print(f"Total correspondências: {len(matches)}")
for m in matches[:15]:
    print("->", m.strip())

# Check for tailwind configuration
config_matches = re.findall(r'tailwind\.config\s*=\s*\{[^}]*\}', text, re.DOTALL)
print("\ntailwind.config:")
for cm in config_matches:
    print(cm)

