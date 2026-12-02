import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

for i in range(len(lines) - 30, len(lines)):
    print(f"{i+1}: {lines[i].strip()}")

