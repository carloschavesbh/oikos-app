import urllib.request

res = urllib.request.urlopen("http://127.0.0.1:8000/lancamentos")
html = res.read().decode("utf-8")

pos = html.find("function abrirModalTransacaoGlobal")
print("Pos de function abrirModalTransacaoGlobal no HTML retornado:", pos)
if pos != -1:
    print(html[pos:pos+300])
else:
    print("NAO ESTA NO HTML!")

