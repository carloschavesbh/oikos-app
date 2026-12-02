import urllib.request, re, subprocess

resp = urllib.request.urlopen('http://127.0.0.1:8000/lancamentos?mes=11&ano=2026')
html = resp.read().decode('utf-8')

scripts = re.findall(r'<script>(.*?)</script>', html, re.DOTALL)
print(f"Total scripts no HTML renderizado: {len(scripts)}")

with open('scratch/temp_rendered_script.js', 'w', encoding='utf-8') as f:
    f.write(scripts[-1])

res = subprocess.run(['node', '--check', 'scratch/temp_rendered_script.js'], capture_output=True, text=True)
print("node --check retorno no renderizado:", res.returncode)
if res.stderr:
    print("Stderr:", res.stderr)
else:
    print("JS Renderizado 100% VALIDO!")

