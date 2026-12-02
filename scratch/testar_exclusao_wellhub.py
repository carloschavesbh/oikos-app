import sqlite3
import urllib.request
import json

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

# 1. Consultar o ID do registro WellHub Júnior de 13/08/2026
cur.execute("""
    SELECT id, data, descricao, valor, conta, pago 
    FROM transacoes 
    WHERE data LIKE '2026-08%' AND LOWER(descricao) LIKE '%wellhub j%'
""")
rows = cur.fetchall()
print("1. Registros encontrados antes da exclusão:")
for r in rows:
    print("   ->", r)

assert len(rows) > 0, "Nenhum registro encontrado para WellHub Júnior em Agosto/2026!"
target_id = rows[0][0]
target_desc = rows[0][2]
target_val = rows[0][3]
print(f"\nAlvo identificado: ID {target_id} - '{target_desc}' - R$ {target_val}")
conn.close()

# 2. Executar o teste chamando a rota de exclusão via POST /api/lancamentos/{id}/excluir
url = f"http://127.0.0.1:8000/api/lancamentos/{target_id}/excluir"
req = urllib.request.Request(
    url,
    data=json.dumps({"id": target_id, "transacao_id": target_id}).encode('utf-8'),
    headers={"Content-Type": "application/json"},
    method="POST"
)

print(f"\n2. Enviando POST para {url}...")
try:
    with urllib.request.urlopen(req) as resp:
        resp_data = json.loads(resp.read().decode('utf-8'))
        print(f"   Status HTTP: {resp.status}")
        print(f"   Resposta da API: {resp_data}")
        assert resp_data.get("sucesso") is True, "API retornou sucesso = False!"
        assert resp_data.get("id") == target_id, f"ID incorreto no retorno: {resp_data.get('id')}"
        print("   -> Sucesso confirmado pela API!")
except Exception as e:
    print(f"   Erro na requisição: {e}")
    raise

# 3. Consultar novamente o banco SQLite para provar que o registro com esse ID NÃO EXISTE MAIS
conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()
cur.execute("SELECT * FROM transacoes WHERE id = ?", (target_id,))
row_after = cur.fetchone()
print(f"\n3. Consulta no banco após exclusão para ID {target_id}: {row_after}")
assert row_after is None, f"FALHA: O registro {target_id} ainda existe no banco de dados!"
print(f"   -> PROVADO: Registro com ID {target_id} foi DE FATO deletado do banco SQLite!")

# 4. Simular carregamento da página /lancamentos?mes=8&ano=2026 (que aciona materializar_recorrencias)
print("\n4. Chamando GET /lancamentos?mes=8&ano=2026 para testar se reaparece ao recarregar a tela...")
page_url = "http://127.0.0.1:8000/lancamentos?mes=8&ano=2026"
with urllib.request.urlopen(urllib.request.Request(page_url)) as page_resp:
    html = page_resp.read().decode('utf-8')
    has_wellhub_jr = "WellHub Júnior" in html or "Wellhub Júnior" in html or "Wellhub Junior" in html
    print(f"   WellHub Júnior reapareceu no HTML de Agosto/2026? {has_wellhub_jr}")
    assert not has_wellhub_jr, "FALHA: O registro reapareceu no HTML após recarregar a tela!"

# 5. Confirmar que não foi reinserido no banco
cur.execute("""
    SELECT id, data, descricao, valor 
    FROM transacoes 
    WHERE data LIKE '2026-08%' AND LOWER(descricao) LIKE '%wellhub j%'
""")
rows_recheck = cur.fetchall()
print(f"5. Checagem final no banco de dados para WellHub Júnior em Agosto/2026: {rows_recheck}")
assert len(rows_recheck) == 0, f"FALHA: WellHub Júnior foi reinserido no banco: {rows_recheck}"
print("   -> PROVADO: WellHub Júnior NÃO reaparece nem no banco nem na tela após recarregar!")

conn.close()
print("\n=======================================================")
print("TODAS AS VALIDAÇÕES FORAM CONCLUÍDAS COM 100% DE SUCESSO!")
print("=======================================================")

