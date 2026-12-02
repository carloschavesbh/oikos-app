import sys, os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.getcwd())

from fastapi.testclient import TestClient
from web_app import app

client = TestClient(app)

resp_nov = client.get("/cartoes?mes=11&ano=2026")
print("Response Nov/2026 status:", resp_nov.status_code)
html_nov = resp_nov.text

print("Has 'Fatura Paga' in Nov/2026?", "Fatura Paga" in html_nov)
print("Has 'Lava e Seca' in Nov/2026?", "Lava e Seca" in html_nov)
print("Has 'Venvanse' in Nov/2026?", "Venvanse" in html_nov)
print("Has '1.935,12' in Nov/2026?", "1.935,12" in html_nov)
print("Has '✓ Fatura Paga' in Nov/2026?", "✓ Fatura Paga" in html_nov)

resp_dez = client.get("/cartoes?mes=12&ano=2026")
print("\nResponse Dez/2026 status:", resp_dez.status_code)
html_dez = resp_dez.text
print("Has 'Pagar Fatura' in Dez/2026?", "Pagar Fatura" in html_dez)
print("Has 'Lava e Seca' in Dez/2026?", "Lava e Seca" in html_dez)

# Check subcategory select in HTML:
print("\nHas 'despesa-cartao-subcategoria' select?", '<select id="despesa-cartao-subcategoria"' in html_nov)
print("Has 'edit-compra-subcategoria' select?", '<select id="edit-compra-subcategoria"' in html_nov)

# Check monetary mask attributes:
print("Has numeric inputmode on despesa-cartao-valor?", 'inputmode="numeric" id="despesa-cartao-valor"' in html_nov or 'id="despesa-cartao-valor" name="valor" required placeholder="R$ 0,00"' in html_nov)
print("Has numeric inputmode on edit-compra-valor?", 'id="edit-compra-valor" name="valor" required placeholder="R$ 0,00"' in html_nov)

