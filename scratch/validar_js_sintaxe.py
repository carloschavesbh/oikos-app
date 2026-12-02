import re
import subprocess

with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    c = f.read()

scripts = re.findall(r'<script.*?>([\s\S]*?)</script>', c)
print('Total scripts em lancamentos.html:', len(scripts))

with open('scratch/temp_lancamentos_script.js', 'w', encoding='utf-8') as out:
    for s in scripts:
        s_clean = re.sub(r'\{\{[\s\S]*?\}\}', '"dummy"', s)
        s_clean = re.sub(r'\{%[\s\S]*?%\}', '/* jinja */', s_clean)
        out.write(s_clean + '\n;\n')

res = subprocess.run(['node', '--check', 'scratch/temp_lancamentos_script.js'], capture_output=True, text=True)
print('Node syntax check return code:', res.returncode)
if res.returncode != 0:
    print('ERRO DE SINTAXE JS:\n', res.stderr)
else:
    print('Sintaxe JS valida!')

