import requests

r = requests.get("http://127.0.0.1:8000/cartoes")
html = r.text

idx = html.find("const COMPRAS_FATURA_MAP =")
print("Trecho COMPRAS_FATURA_MAP:")
print(html[idx:idx+500])

idx2 = html.find("if (urlParams.get('demo_drawer') === '1'")
print("\nTrecho demo_drawer:")
print(html[idx2:idx2+500])

