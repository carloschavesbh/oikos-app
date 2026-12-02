import urllib.request, json

req = urllib.request.urlopen('http://127.0.0.1:8000/api/opcoes-transacao-global')
data = json.loads(req.read().decode('utf-8'))
print('Keys:', list(data.keys()))
print('Cartoes count:', len(data.get('cartoes', [])))
for c in data.get('cartoes', []):
    print('Cartao:', c)
print('Contas count:', len(data.get('contas', [])))
for ct in data.get('contas', [])[:3]:
    print('Conta:', ct)
print('Hoje:', data.get('hoje'))

