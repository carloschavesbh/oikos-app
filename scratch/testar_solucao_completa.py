# -*- coding: utf-8 -*-
"""
Validação completa das correções de separação de ícone, nome e ID de conta bancária.
Testa:
1. /api/opcoes-transacao-global: contrato de dados limpos.
2. /api/recorrencias/listar: contrato de dados com icone_arquivo e conta limpa.
3. Criação de despesa recorrente com 99Pay.
4. Criação de despesa avulsa com Mercado Pago.
5. Transferência entre contas (Mercado Pago -> 99Pay).
6. Resiliência de resolver_conta_bancaria a parâmetros com vazamento de .svg.
7. Verificação de integridade do banco e ausência de .svg na coluna conta.
"""
import sys
import os
import shutil
import sqlite3

sys.path.insert(0, os.path.abspath("."))
os.environ["OIKOS_DB_PATH"] = "scratch/temp_validacao_icones.db"

# Cria cópia do banco para testes
shutil.copy2("financas_remodelacao.db", "scratch/temp_validacao_icones.db")

from fastapi.testclient import TestClient
import web_app
from web_app import app, conectar_db, resolver_conta_bancaria

client = TestClient(app)

def testar_opcoes_transacao_global():
    print("--- 1. Testando /api/opcoes-transacao-global ---")
    res = client.get("/api/opcoes-transacao-global")
    assert res.status_code == 200, f"Status code: {res.status_code}"
    data = res.json()
    assert data["sucesso"] is True
    assert len(data["contas"]) > 0
    for c in data["contas"]:
        nome = c["nome"]
        icone = c.get("icone_arquivo", "")
        print(f"  Conta ID {c['id']}: '{nome}' | Arquivo Icone: '{icone}'")
        assert not nome.lower().endswith(".svg"), f"Nome de conta contém .svg: {nome}"
        assert ".svg" not in nome.lower(), f"Nome de conta contém .svg: {nome}"
        assert icone.endswith(".svg") or icone.endswith(".png"), f"Icone não tem extensão válida: {icone}"
    print("  [OK] /api/opcoes-transacao-global em conformidade total!")

def testar_listar_recorrencias():
    print("\n--- 2. Testando /api/recorrencias/listar ---")
    res = client.get("/api/recorrencias/listar")
    assert res.status_code == 200, f"Status code: {res.status_code}"
    data = res.json()
    assert data["sucesso"] is True
    for r in data["recorrencias"][:5]:
        desc = r["descricao"]
        conta = r.get("conta", "")
        icone = r.get("icone_arquivo", "")
        print(f"  Recorrência: '{desc}' | Conta: '{conta}' | Icone: '{icone}'")
        assert ".svg" not in conta.lower(), f"Conta de recorrência contém .svg: {conta}"
        assert icone.endswith(".svg"), f"Icone de recorrência inválido: {icone}"
    print("  [OK] /api/recorrencias/listar em conformidade total!")

def testar_resolver_conta_bancaria():
    print("\n--- 3. Testando função resolver_conta_bancaria ---")
    conn = conectar_db()
    try:
        # Caso 1: ID numérico
        cid, cnome = resolver_conta_bancaria(conn, 1779)
        assert cid == 1779 and cnome == "99Pay", f"Falha ID int 1779: {cid}, {cnome}"

        # Caso 2: ID string
        cid, cnome = resolver_conta_bancaria(conn, "1779")
        assert cid == 1779 and cnome == "99Pay", f"Falha ID str 1779: {cid}, {cnome}"

        # Caso 3: Nome puro
        cid, cnome = resolver_conta_bancaria(conn, "99Pay")
        assert cid == 1779 and cnome == "99Pay", f"Falha Nome 99Pay: {cid}, {cnome}"

        # Caso 4: String com .svg vazado (cenário do bug)
        cid, cnome = resolver_conta_bancaria(conn, "99pay.svg 99Pay")
        assert cid == 1779 and cnome == "99Pay", f"Falha .svg vazado: {cid}, {cnome}"

        # Caso 5: Mercado Pago com .svg vazado
        cid, cnome = resolver_conta_bancaria(conn, "mercadopago.svg Mercado Pago")
        assert cid == 1 and cnome == "Mercado Pago", f"Falha MP vazado: {cid}, {cnome}"

        # Caso 6: Dinheiro / Carteira com .svg vazado
        cid, cnome = resolver_conta_bancaria(conn, "carteira.svg Dinheiro / Carteira")
        assert cid == 2 and cnome == "Dinheiro / Carteira", f"Falha Carteira: {cid}, {cnome}"

        print("  [OK] resolver_conta_bancaria sanitiza e resolve com 100% de precisão!")
    finally:
        conn.close()

def testar_criacao_despesa_recorrente_99pay():
    print("\n--- 4. Testando criação de despesa recorrente com 99Pay ---")
    payload = {
        "descricao": "Teste Recorrência 99Pay Validação",
        "categoria": "Moradia/Contas",
        "valor": "125,50",
        "conta": "1779", # ID enviado pelo novo select
        "dia_vencimento": "15",
        "meses_duracao": "3",
        "data_inicio": "2026-11-15"
    }
    res = client.post("/api/recorrencias", data=payload)
    assert res.status_code == 200, f"Erro status {res.status_code}: {res.text}"
    data = res.json()
    assert data["sucesso"] is True
    print(f"  Resultado: {data['mensagem']}")

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, data, descricao, valor, conta, conta_id FROM transacoes WHERE descricao = ?", (payload["descricao"],))
        rows = cur.fetchall()
        assert len(rows) == 3, f"Esperado 3 parcelas, obtido {len(rows)}"
        for r in rows:
            print(f"  Transação gravada: Data={r['data']} | Conta='{r['conta']}' | ContaID={r['conta_id']}")
            assert r["conta"] == "99Pay", f"Conta não é '99Pay': {r['conta']}"
            assert r["conta_id"] == 1779, f"Conta ID não é 1779: {r['conta_id']}"
            assert ".svg" not in r["conta"].lower(), f"Vazou .svg na coluna conta: {r['conta']}"
        print("  [OK] Despesa recorrente gravada perfeitamente na conta 99Pay (ID 1779)!")
    finally:
        conn.close()

def testar_criacao_despesa_avulsa_mercadopago():
    print("\n--- 5. Testando criação de despesa avulsa com Mercado Pago ---")
    payload = {
        "data": "2026-11-03",
        "tipo": "despesa",
        "valor": "45,90",
        "descricao": "Teste Despesa Avulsa Mercado Pago",
        "categoria": "Alimentação",
        "conta": "1", # ID enviado pelo novo select
        "pago": "1"
    }
    res = client.post("/api/lancamentos", data=payload)
    assert res.status_code == 200, f"Erro status {res.status_code}: {res.text}"
    data = res.json()
    assert data["sucesso"] is True
    print(f"  Resultado: {data['mensagem']}")

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, data, descricao, valor, conta, conta_id FROM transacoes WHERE descricao = ?", (payload["descricao"],))
        r = cur.fetchone()
        assert r is not None
        print(f"  Transação gravada: Data={r['data']} | Conta='{r['conta']}' | ContaID={r['conta_id']}")
        assert r["conta"] == "Mercado Pago", f"Conta não é 'Mercado Pago': {r['conta']}"
        assert r["conta_id"] == 1, f"Conta ID não é 1: {r['conta_id']}"
        assert ".svg" not in r["conta"].lower(), f"Vazou .svg na coluna conta: {r['conta']}"
        print("  [OK] Despesa avulsa gravada perfeitamente na conta Mercado Pago (ID 1)!")
    finally:
        conn.close()

def testar_transferencia_entre_contas():
    print("\n--- 6. Testando transferência entre contas (Mercado Pago -> 99Pay) ---")
    payload = {
        "conta_origem_id": "1", # Mercado Pago
        "conta_destino_id": "1779", # 99Pay
        "valor": "50,00",
        "data": "2026-11-03",
        "descricao": "Transferência Teste Validação"
    }
    res = client.post("/api/transferencias", data=payload)
    assert res.status_code == 200, f"Erro status {res.status_code}: {res.text}"
    data = res.json()
    assert data["sucesso"] is True
    print(f"  Resultado: {data['mensagem']}")

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, data, descricao, valor, tipo, conta, conta_id, conta_destino_id FROM transacoes WHERE descricao = ?", (payload["descricao"],))
        r = cur.fetchone()
        assert r is not None
        print(f"  Transferência gravada: Tipo={r['tipo']} | Origem='{r['conta']}' (ID {r['conta_id']}) -> Destino ID {r['conta_destino_id']}")
        assert r["conta"] == "Mercado Pago"
        assert r["conta_id"] == 1
        assert r["conta_destino_id"] == 1779
        assert ".svg" not in r["conta"].lower()
        print("  [OK] Transferência interna gravada com sucesso sem erro 422 e com integridade total!")
    finally:
        conn.close()

def testar_resiliencia_vazamento_svg_em_transferencia():
    print("\n--- 7. Testando resiliência a string com .svg vazado em transferência ---")
    # Caso um client antigo envie o texto que continha .svg
    payload = {
        "conta_origem_id": "mercadopago.svg Mercado Pago",
        "conta_destino_id": "99pay.svg 99Pay",
        "valor": "30,00",
        "data": "2026-11-03",
        "descricao": "Transferência Resiliente com SVG Vazado"
    }
    res = client.post("/api/transferencias", data=payload)
    assert res.status_code == 200, f"Erro status {res.status_code}: {res.text}"
    data = res.json()
    assert data["sucesso"] is True
    print(f"  Resultado: {data['mensagem']}")

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, data, descricao, valor, tipo, conta, conta_id, conta_destino_id FROM transacoes WHERE descricao = ?", (payload["descricao"],))
        r = cur.fetchone()
        assert r is not None
        print(f"  Transferência gravada: Origem='{r['conta']}' (ID {r['conta_id']}) -> Destino ID {r['conta_destino_id']}")
        assert r["conta"] == "Mercado Pago"
        assert r["conta_id"] == 1
        assert r["conta_destino_id"] == 1779
        print("  [OK] Backend aceitou e sanitizou com perfeição a requisição resiliente!")
    finally:
        conn.close()

if __name__ == "__main__":
    testar_opcoes_transacao_global()
    testar_listar_recorrencias()
    testar_resolver_conta_bancaria()
    testar_criacao_despesa_recorrente_99pay()
    testar_criacao_despesa_avulsa_mercadopago()
    testar_transferencia_entre_contas()
    testar_resiliencia_vazamento_svg_em_transferencia()
    print("\n========================================================")
    print("TODOS OS TESTES AUTOMATIZADOS FORAM CONCLUÍDOS COM SUCESSO!")
    print("========================================================")

