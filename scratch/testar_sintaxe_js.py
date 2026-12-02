import subprocess

js_code = """
const { chromium } = require('playwright');
"""
# Vamos ver se node consegue rodar um script com Chrome DevTools Protocol ou checar sintaxe do <script>
with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    html = f.read()

import re
scripts = re.findall(r'<script>(.*?)</script>', html, re.DOTALL)
print(f"Total de blocos script: {len(scripts)}")

# Salvar o último bloco script num arquivo .js temporário e rodar `node --check`
with open('scratch/temp_lancamentos_script.js', 'w', encoding='utf-8') as f:
    f.write(scripts[-1])

res = subprocess.run(['node', '--check', 'scratch/temp_lancamentos_script.js'], capture_output=True, text=True)
print("node --check retorno:", res.returncode)
if res.stderr:
    print("Stderr:", res.stderr)
else:
    print("Sintaxe JS do último bloco está 100% válida!")

