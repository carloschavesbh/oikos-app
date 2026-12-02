import requests

r = requests.get("http://127.0.0.1:8000/api/cartoes/compras/21")
print("Status GET /api/cartoes/compras/21:", r.status_code)
if r.status_code == 200:
    print("Response JSON:", r.json())
else:
    print("Response text:", r.text[:200])

