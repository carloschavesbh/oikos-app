with open('templates/lancamentos.html', encoding='utf-8') as f:
    c = f.read()

idx = c.find("async function salvarLancamento")
if idx != -1:
    print(c[idx:idx+1200].encode('ascii', 'replace').decode('ascii'))

