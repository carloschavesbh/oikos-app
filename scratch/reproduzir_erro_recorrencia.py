import sys, os
sys.path.insert(0, os.path.abspath("."))
from fastapi.testclient import TestClient
import web_app

client = TestClient(web_app.app)

print("=== REPRODUÇÃO LOCAL DOS 3 CENÁRIOS ===")

# Cenário 1: Despesa recorrente com 99Pay
print("\n[Cenário 1] POST /api/recorrencias com 99Pay:")
try:
    # Testando com conta='99pay.svg 99Pay' (se o value do select foi preenchido com o texto do option)
    res_err1 = client.post('/api/recorrencias', data={
        'descricao': 'Conta Teste 99Pay',
        'categoria': 'HABITAÇÃO',
        'valor': '120,00',
        'dia_vencimento': 15,
        'conta': '99pay.svg 99Pay',
        'meses_duracao': 6,
        'data_inicio': '2026-11-01'
    })
    print("Resposta com conta='99pay.svg 99Pay':", res_err1.status_code, res_err1.json())
except Exception as e:
    import traceback
    traceback.print_exc()

# Testando com conta='1779' (ID numérico de 99Pay)
try:
    res_id1 = client.post('/api/recorrencias', data={
        'descricao': 'Conta Teste 99Pay por ID',
        'categoria': 'HABITAÇÃO',
        'valor': '120,00',
        'dia_vencimento': 15,
        'conta': '1779',
        'meses_duracao': 6,
        'data_inicio': '2026-11-01'
    })
    print("Resposta com conta='1779':", res_id1.status_code, res_id1.json())
except Exception as e:
    import traceback
    traceback.print_exc()

# Cenário 2: Despesa avulsa usando Mercado Pago
print("\n[Cenário 2] POST /api/lancamentos com Mercado Pago:")
try:
    res_err2 = client.post('/api/lancamentos', data={
        'data': '2026-11-03',
        'tipo': 'despesa',
        'valor': '45,50',
        'descricao': 'Compra Teste MP',
        'categoria': 'Alimentação',
        'subcategoria': 'Supermercado',
        'conta': 'mercadopago.svg Mercado Pago',
        'pago': 0
    })
    print("Resposta com conta='mercadopago.svg Mercado Pago':", res_err2.status_code, res_err2.json())
except Exception as e:
    import traceback
    traceback.print_exc()

# Cenário 3: Transferência entre contas
print("\n[Cenário 3] POST /api/transferencias entre contas:")
try:
    res3 = client.post('/api/transferencias', data={
        'conta_origem_id': 'mercadopago.svg Mercado Pago',  # Se o select enviar o texto do option
        'conta_destino_id': '99pay.svg 99Pay',
        'valor': '50,00',
        'data': '2026-11-03',
        'descricao': 'Transferência Teste SVG'
    })
    print("Resposta transferência com texto:", res3.status_code, res3.text)
except Exception as e:
    import traceback
    traceback.print_exc()

try:
    res3_valid = client.post('/api/transferencias', data={
        'conta_origem_id': 1,
        'conta_destino_id': 1779,
        'valor': '50,00',
        'data': '2026-11-03',
        'descricao': 'Transferência Teste IDs'
    })
    print("Resposta transferência com IDs:", res3_valid.status_code, res3_valid.json())
except Exception as e:
    import traceback
    traceback.print_exc()
