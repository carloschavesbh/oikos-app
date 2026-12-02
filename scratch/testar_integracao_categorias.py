import urllib.request
import json

base_url = 'http://127.0.0.1:8000'

def test_get(endpoint):
    req = urllib.request.Request(f"{base_url}{endpoint}")
    with urllib.request.urlopen(req) as resp:
        print(f"GET {endpoint} -> Status: {resp.status}")
        return resp.read()

# 1. Testar páginas HTML
test_get('/categorias')
test_get('/pagaleve')
test_get('/drive')
test_get('/planejamento')

# 2. Testar /api/opcoes-transacao-global
raw_opc = test_get('/api/opcoes-transacao-global')
opc = json.loads(raw_opc.decode('utf-8'))
print("Categorias Despesa (primeiras 5):", opc.get('categorias_despesa', [])[:5])
print("Categorias Receita:", opc.get('categorias_receita', []))
mapa = opc.get('mapa_subcategorias', {})
print("Subcategorias de Habitação:", mapa.get('Habitação'))
print("Subcategorias de Alimentação:", mapa.get('Alimentação'))

# 3. Testar /api/categorias
raw_cats = test_get('/api/categorias')
cats = json.loads(raw_cats.decode('utf-8'))
print(f"Total de categorias na API: {len(cats.get('categorias', []))}")

# 4. Testar criação e exclusão segura de categoria temporária de teste
print("\n--- Testando criação de categoria temporária ---")
payload_cat = json.dumps({"nome": "Categoria Teste Temporária", "tipo": "despesa", "icone": "🧪", "cor": "#10b981"}).encode('utf-8')
req_post = urllib.request.Request(f"{base_url}/api/categorias", data=payload_cat, headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req_post) as resp:
    res_criar = json.loads(resp.read().decode('utf-8'))
    print("Criar categoria:", res_criar)
    temp_id = res_criar.get('id')

if temp_id:
    # Criar subcategoria temporária
    payload_sub = json.dumps({"grupo_id": temp_id, "nome": "Subcat Teste", "icone": "🧪"}).encode('utf-8')
    req_sub = urllib.request.Request(f"{base_url}/api/subcategorias", data=payload_sub, headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req_sub) as resp:
        res_sub = json.loads(resp.read().decode('utf-8'))
        print("Criar subcategoria:", res_sub)
        sub_id = res_sub.get('id')

    # Excluir subcategoria
    req_del_sub = urllib.request.Request(f"{base_url}/api/subcategorias/{sub_id}/excluir", data=b'', headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req_del_sub) as resp:
        print("Excluir subcategoria:", json.loads(resp.read().decode('utf-8')))

    # Excluir categoria
    req_del_cat = urllib.request.Request(f"{base_url}/api/categorias/{temp_id}/excluir", data=b'', headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req_del_cat) as resp:
        print("Excluir categoria:", json.loads(resp.read().decode('utf-8')))

print("\nTodos os testes de API foram executados com sucesso!")

