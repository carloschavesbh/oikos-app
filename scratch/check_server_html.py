import urllib.request

res = urllib.request.urlopen("http://127.0.0.1:8000/lancamentos")
html = res.read().decode("utf-8")

print("modal-transacao-global no HTML retornado:", "modal-transacao-global" in html)
print("tab-global-cartao no HTML retornado:", "tab-global-cartao" in html)
print("templates/base.html no HTML?", "base.html" in html)

if "modal-transacao-global" not in html:
    # Vamos ver o final do HTML retornado
    print("Últimos 1000 caracteres do HTML retornado:")
    print(html[-1000:])

