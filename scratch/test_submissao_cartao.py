import urllib.request
import json
import sqlite3

payload = {
    "cartao_id": 40,  # Cartão Inter Aparecida
    "descricao": "Teste Automatizado Empréstimo Pix",
    "valor": 100.0,
    "juros": 14.25,
    "total_fatura": 114.25,
    "data_compra": "2026-11-08",
    "categoria": "Empréstimo",
    "subcategoria": "Pix Parcelado",
    "responsavel": "Carlos",
    "parcelas": 1,
    "fatura_destino": "atual",
    "creditar_receita": True,
    "conta_destino_id": 1779,  # 99Pay
    "descricao_receita": "Crédito Casado Teste - Empréstimo Pix",
    "categoria_receita": "Empréstimo / Aporte"
}

req = urllib.request.Request(
    "http://127.0.0.1:8000/api/cartoes/compras",
    data=json.dumps(payload).encode("utf-8"),
    headers={"Content-Type": "application/json"}
)

try:
    res = urllib.request.urlopen(req)
    res_data = json.loads(res.read().decode())
    print("Resposta API:", res_data)
    assert res_data.get("sucesso") is True, "Falha na resposta da API"
    
    # Conferir no banco
    conn = sqlite3.connect("financas.db")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    
    # 1. Compra no cartão
    cur.execute("SELECT * FROM transacoes WHERE descricao LIKE '%Teste Automatizado Empréstimo Pix%'")
    rows_compra = cur.fetchall()
    print("Compras encontradas no cartão:", len(rows_compra))
    for r in rows_compra:
        print(f"ID {r['id']}: desc='{r['descricao']}', valor={r['valor']}, juros={r['juros']}, conta='{r['conta']}', pago={r['pago']}")
        assert float(r['valor']) == 114.25, f"Valor na fatura deveria ser 114.25, obtido {r['valor']}"
        assert float(r['juros']) == 14.25, f"Juros deveria ser 14.25, obtido {r['juros']}"

    # 2. Receita creditada na conta 99Pay
    cur.execute("SELECT * FROM transacoes WHERE descricao LIKE '%Crédito Casado Teste%'")
    rows_receita = cur.fetchall()
    print("Receitas creditadas:", len(rows_receita))
    for r in rows_receita:
        print(f"ID {r['id']}: desc='{r['descricao']}', valor={r['valor']}, conta='{r['conta']}', pago={r['pago']}")
        assert float(r['valor']) == 100.0, f"Valor creditado deveria ser 100.00, obtido {r['valor']}"

    # Limpeza dos registros de teste
    cur.execute("DELETE FROM transacoes WHERE descricao LIKE '%Teste Automatizado Empréstimo Pix%' OR descricao LIKE '%Crédito Casado Teste%'")
    conn.commit()
    conn.close()
    print("Limpeza dos dados de teste realizada com sucesso!")

except Exception as e:
    print("Erro durante o teste:", e)
    raise

