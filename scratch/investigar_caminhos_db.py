import os, re, glob

services = glob.glob('*.py')
for s in services:
    with open(s, 'r', encoding='utf-8') as f:
        code = f.read()
    db_matches = re.findall(r'(?:financas_\w+\.db|DB_PATH\s*=\s*[^\n]+|conectar_db\([^\)]*\))', code)
    if db_matches:
        print(f"=== {s} ===")
        for m in db_matches:
            print("  ", m.strip())

