import urllib.request
html = urllib.request.urlopen('http://127.0.0.1:8000/lancamentos?mes=11&ano=2026').read().decode('utf-8')

idx = html.find('id="linha-tr-2708"')
end_idx = html.find('</tr>', idx)
print(html[idx:end_idx+5])

