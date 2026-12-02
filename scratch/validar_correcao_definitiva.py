# -*- coding: utf-8 -*-
"""
Validação definitiva:
1. Contrato da API /api/opcoes-transacao-global
2. Simulação exata de formatarTextoOpcaoConta
3. Teste de criação e salvamento de despesa recorrente na 99Pay
"""
import sys
import os
import shutil
import re

sys.path.insert(0, os.path.abspath("."))
os.environ["OIKOS_DB_PATH"] = "scratch/temp_validacao_recorrencia.db"

shutil.copy2("financas_remodelacao.db", "scratch/temp_validacao_recorrencia.db")

from fastapi.testclient import TestClient
from web_app import app, conectar_db

client = TestClient(app)

def simular_formatar_texto_opcao_conta(c):
    nome = re.sub(r'[\w\-]+\.(svg|png)', '', c.get("nome", ""), flags=re.IGNORECASE).strip()
    if c.get("tipo") == "cofrinho":
        icone_str = str(c.get("icone") or "").strip()
        emoji = icone_str if (icone_str and not icone_str.lower().endswith(('.svg', '.png'))) else "🏛️"
        if not nome.startswith("🏛️") and not nome.startswith("🏦"):
            return f"{emoji} {nome}".strip()
        return nome
    
    icone = str(c.get("icone") or "").strip()
    if icone and not icone.lower().endswith(('.svg', '.png')):
        return f"{icone} {nome}".strip()
    
    return nome

def testar():
    print("=== 1. Validando /api/opcoes-transacao-global ===")
    res = client.get("/api/opcoes-transacao-global")
    assert res.status_code == 200
    data = res.json()
    assert data["sucesso"] is True
    
    contas = data["contas"]
    print(f"Total de contas retornadas: {len(contas)}")
    
    c_99 = next((c for c in contas if c["id"] == 1779), None)
    assert c_99 is not None, "99Pay não encontrada"
    assert c_99["nome"] == "99Pay"
    assert c_99["icone"] == "", f"icone deveria ser vazio para 99Pay, obtido: {c_99['icone']}"
    assert c_99["icone_arquivo"] == "99pay.svg"
    texto_99 = simular_formatar_texto_opcao_conta(c_99)
    print(f"  [99Pay] Option text: '{texto_99}' | Value: '{c_99['id']}'")
    assert texto_99 == "99Pay", f"Texto inesperado: {texto_99}"

    c_mp = next((c for c in contas if c["id"] == 1), None)
    assert c_mp is not None, "Mercado Pago não encontrada"
    assert c_mp["nome"] == "Mercado Pago"
    assert c_mp["icone"] == ""
    assert c_mp["icone_arquivo"] == "mercadopago.svg"
    texto_mp = simular_formatar_texto_opcao_conta(c_mp)
    print(f"  [Mercado Pago] Option text: '{texto_mp}' | Value: '{c_mp['id']}'")
    assert texto_mp == "Mercado Pago"

    c_carteira = next((c for c in contas if c["id"] == 2), None)
    assert c_carteira is not None
    assert c_carteira["nome"] == "Dinheiro / Carteira"
    assert c_carteira["icone"] == ""
    texto_carteira = simular_formatar_texto_opcao_conta(c_carteira)
    print(f"  [Dinheiro / Carteira] Option text: '{texto_carteira}' | Value: '{c_carteira['id']}'")
    assert texto_carteira == "Dinheiro / Carteira"

    c_bv = next((c for c in contas if "acordo bv" in c["nome"].lower()), None)
    assert c_bv is not None
    texto_bv = simular_formatar_texto_opcao_conta(c_bv)
    print(ascii(f"  [Cofrinho BV] Option text: '{texto_bv}' | Value: '{c_bv['id']}'"))
    assert "🏛️" in texto_bv or "🏦" in texto_bv or "\\U0001f3db" in ascii(texto_bv) or "\\U0001f3e6" in ascii(texto_bv), f"Esperava emoji no cofrinho, obtido: {ascii(texto_bv)}"

    print("\n=== 2. Validando Criação de Despesa Recorrente com 99Pay ===")
    payload = {
        "descricao": "Assinatura YouCine 2026",
        "categoria": "Streaming",
        "valor": "29,90",
        "conta": "1779", # ID numérico enviado pelo select
        "dia_vencimento": "10",
        "meses_duracao": "6",
        "data_inicio": "2026-11-10"
    }
    res_rec = client.post("/api/recorrencias", data=payload)
    assert res_rec.status_code == 200, f"Erro status {res_rec.status_code}: {res_rec.text}"
    rec_data = res_rec.json()
    assert rec_data["sucesso"] is True
    print(f"  Resposta API: {rec_data['mensagem']}")

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, data, descricao, valor, conta, conta_id FROM transacoes WHERE descricao = ?", (payload["descricao"],))
        rows = cur.fetchall()
        print(f"  Total de parcelas gravadas: {len(rows)}")
        assert len(rows) == 6
        for r in rows:
            assert r["conta"] == "99Pay", f"Conta incorreta: {r['conta']}"
            assert r["conta_id"] == 1779, f"Conta ID incorreto: {r['conta_id']}"
            assert ".svg" not in r["conta"].lower()
        print(f"  [OK] Todas as {len(rows)} parcelas foram gravadas na 99Pay com conta_id=1779!")
    finally:
        conn.close()

    print("\n=======================================================")
    print("TODAS AS VALIDAÇÕES FORAM CONCLUÍDAS COM SUCESSO TOTAL!")
    print("=======================================================")

if __name__ == "__main__":
    testar()
