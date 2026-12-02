import urllib.request, re

resp = urllib.request.urlopen('http://127.0.0.1:8000/lancamentos?mes=11&ano=2026')
html = resp.read().decode('utf-8')
scripts = re.findall(r'<script>(.*?)</script>', html, re.DOTALL)
for i, s in enumerate(scripts):
    print(f"Script {i}: {len(s)} chars, tem abrirGaveta: {'abrirGaveta' in s}")
    if 'abrirGaveta' in s:
        # testar node --check nesse script especifico
        import subprocess
        with open(f'scratch/script_{i}.js', 'w', encoding='utf-8') as f:
            f.write(s)
        res = subprocess.run(['node', '--check', f'scratch/script_{i}.js'], capture_output=True, text=True)
        print(f"  node --check no script {i}: {res.returncode}")
        if res.stderr:
            print(f"  stderr: {res.stderr}")

