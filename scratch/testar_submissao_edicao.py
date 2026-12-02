import requests

payload = {
    "id": 21,
    "descricao": "WellHub Júnior",
    "valor": 119.99,
    "valor_base": 119.99,
    "juros": 0.0,
    "total_fatura": 119.99,
    "data_compra": "2026-11-07",
    "data": "2026-12-07",
    "categoria": "Academia / Wellhub",
    "subcategoria": "Geral",
    "titular": "Carlos"
}

r = requests.post("http://127.0.0.1:8000/api/cartoes/compras/21/editar", json=payload)
print("Status POST /api/cartoes/compras/21/editar:", r.status_code)
print("Response:", r.text)
assert r.status_code == 200, f"Erro status: {r.status_code}"
assert r.json().get("sucesso") is True, f"Erro sucesso: {r.text}"
print("Submissão do formulário testada e validada com sucesso!")

