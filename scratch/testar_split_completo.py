# -*- coding: utf-8 -*-
"""
Script de validação automatizada de ponta a ponta para Pagamento Dividido (Split).
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sqlite3
import requests
import json

def testar_split_drive_e_lancamentos():
    print("=== INICIANDO TESTE DO SISTEMA DE SPLIT ===")

    # Teste 1: Criar Abastecimento com Split via chamada na API ou função direta
    from web_app import conectar_db, formatar_moeda_br, calcular_metricas_drive_consolidado
    import saldo_service

    conn = conectar_db()
    cur = conn.cursor()

    # Guarda saldos antes
    saldo_antes = saldo_service.calcular_saldo_consolidado(conn)
    saldos_det_antes = {c["conta_nome"]: float(c["saldo_atual"]) for c in saldo_antes.get("contas", [])}
    mp_antes = saldos_det_antes.get("Mercado Pago", 0.0)
    din_antes = saldos_det_antes.get("Dinheiro / Carteira", 0.0)
    print(f"Saldos Iniciais -> Mercado Pago: R$ {mp_antes:.2f} | Dinheiro: R$ {din_antes:.2f}")

    # Obtém métricas Drive antes
    metricas_antes, abasts_antes = calcular_metricas_drive_consolidado(conn)
    litros_antes = sum(a["litros"] for a in abasts_antes)
    total_pago_antes = sum(a["valor_pago"] for a in abasts_antes)

    # Simula chamada POST em /motorista/abastecer
    from fastapi.testclient import TestClient
    from web_app import app

    client = TestClient(app)

    payload_abast = {
        "data": "2026-11-04",
        "valor_pago": "35.00",
        "litros": "10.000",
        "valor_bomba": "35.00",
        "combustivel": "Gasolina Comum",
        "posto": "Posto Teste Split Unit",
        "hodometro": "188500",
        "split_pagamento": "1",
        "conta": "Mercado Pago",
        "conta_2": "Dinheiro / Carteira",
        "valor_pago_1": "25.00",
        "valor_pago_2": "10.00",
        "tanque_cheio": "0",
        "observacao": "Teste Automatizado Split"
    }

    res = client.post("/motorista/abastecer", data=payload_abast)
    print("Status /motorista/abastecer:", res.status_code)
    assert res.status_code == 200, f"Falha ao registrar: {res.text}"
    resp_json = res.json()
    print("Resposta:", resp_json.get("mensagem"))

    # Verifica registro em veiculo_abastecimentos
    cur.execute("SELECT * FROM veiculo_abastecimentos WHERE posto = 'Posto Teste Split Unit' ORDER BY id DESC LIMIT 1")
    abast_row = cur.fetchone()
    assert abast_row is not None, "Abastecimento não foi gravado!"
    abast_id = abast_row["id"]
    t1_id = abast_row["transacao_id"]
    t2_id = abast_row["transacao_2_id"]
    print(f"Abastecimento ID: {abast_id} | Transação 1: {t1_id} | Transação 2: {t2_id}")

    assert abast_row["split_pagamento"] == 1, "split_pagamento deve ser 1"
    assert abast_row["valor_pago_1"] == 25.0, "valor_pago_1 deve ser 25.0"
    assert abast_row["valor_pago_2"] == 10.0, "valor_pago_2 deve ser 10.0"
    assert abast_row["valor_pago"] == 35.0, "valor_pago deve ser 35.0"
    assert abast_row["litros"] == 10.0, "litros deve ser 10.0"

    # Verifica as 2 transações geradas
    cur.execute("SELECT id, descricao, valor, conta, status_rateio FROM transacoes WHERE id = ?", (t1_id,))
    tr1 = cur.fetchone()
    cur.execute("SELECT id, descricao, valor, conta, status_rateio FROM transacoes WHERE id = ?", (t2_id,))
    tr2 = cur.fetchone()

    assert tr1 is not None and tr1["valor"] == 25.0 and "Mercado Pago" in tr1["conta"], f"Tr1 incorreta: {dict(tr1)}"
    assert tr2 is not None and tr2["valor"] == 10.0 and "Dinheiro" in tr2["conta"], f"Tr2 incorreta: {dict(tr2)}"
    print(f"Transação 1 confirmada: {tr1['descricao']} = R$ {tr1['valor']} ({tr1['conta']})")
    print(f"Transação 2 confirmada: {tr2['descricao']} = R$ {tr2['valor']} ({tr2['conta']})")

    # Verifica saldos pós-abastecimento
    saldo_depois = saldo_service.calcular_saldo_consolidado(conn)
    saldos_det_depois = {c["conta_nome"]: float(c["saldo_atual"]) for c in saldo_depois.get("contas", [])}
    mp_depois = saldos_det_depois.get("Mercado Pago", 0.0)
    din_depois = saldos_det_depois.get("Dinheiro / Carteira", 0.0)

    print(f"Saldos Pós-Split -> Mercado Pago: R$ {mp_depois:.2f} (diff -R$ {mp_antes - mp_depois:.2f}) | Dinheiro: R$ {din_depois:.2f} (diff -R$ {din_antes - din_depois:.2f})")
    assert round(mp_antes - mp_depois, 2) == 25.0, "Débito Mercado Pago deve ser exatamente R$ 25,00"
    assert round(din_antes - din_depois, 2) == 10.0, "Débito Dinheiro deve ser exatamente R$ 10,00"

    # Verifica se os litros no Drive não foram duplicados
    metricas_depois, abasts_depois = calcular_metricas_drive_consolidado(conn)
    litros_depois = sum(a["litros"] for a in abasts_depois)
    assert round(litros_depois - litros_antes, 3) == 10.0, f"Litros aumentaram incorretamente: {litros_depois - litros_antes}"
    print(f"Validação de Litros Únicos no Drive: SUCESSO (exatamente 10.0L computados: {litros_antes:.3f}L -> {litros_depois:.3f}L)")

    # Teste 2: Editar o Abastecimento com Split (Alterar para R$ 40: R$ 30 MP + R$ 10 Dinheiro)
    payload_edit = {
        "data": "2026-11-04",
        "valor_pago": "40.00",
        "litros": "10.000",
        "valor_bomba": "40.00",
        "combustivel": "Gasolina Comum",
        "posto": "Posto Teste Split Unit",
        "hodometro": "188500",
        "split_pagamento": "1",
        "conta": "Mercado Pago",
        "conta_2": "Dinheiro / Carteira",
        "valor_pago_1": "30.00",
        "valor_pago_2": "10.00"
    }
    res_edit = client.post(f"/api/drive/abastecimentos/{abast_id}", data=payload_edit)
    assert res_edit.status_code == 200, f"Falha na edição: {res_edit.text}"
    print("Edição do abastecimento com split: SUCESSO")

    cur.execute("SELECT valor FROM transacoes WHERE id = ?", (t1_id,))
    assert cur.fetchone()[0] == 30.0, "Transação 1 não foi atualizada para R$ 30,00"

    # Teste 3: Excluir o abastecimento de teste
    res_del = client.post(f"/api/drive/abastecimentos/{abast_id}/excluir")
    assert res_del.status_code == 200, f"Falha na exclusão: {res_del.text}"
    print("Exclusão do abastecimento com split: SUCESSO")

    # Verifica se as transações foram limpas
    cur.execute("SELECT COUNT(*) FROM transacoes WHERE id IN (?, ?)", (t1_id, t2_id))
    assert cur.fetchone()[0] == 0, "Transações órfãs ficaram no banco após exclusão!"
    print("Limpeza das transações financeiras órfãs: SUCESSO (0 transações remanescentes)")

    # Teste 4: Lançamento de Despesa comum com split em /api/lancamentos
    payload_lanc = {
        "data": "2026-11-04",
        "tipo": "despesa",
        "valor": "100.00",
        "descricao": "Supermercado Teste Split",
        "categoria": "Alimentação",
        "subcategoria": "Compras do Mês",
        "conta": "1",  # Mercado Pago
        "pago": 1,
        "split_pagamento": "1",
        "conta_2": "2",  # Dinheiro / Carteira
        "valor_1": "60.00",
        "valor_2": "40.00"
    }
    res_lanc = client.post("/api/lancamentos", data=payload_lanc)
    assert res_lanc.status_code == 200, f"Falha no lançamento com split: {res_lanc.text}"
    print("Resposta /api/lancamentos com split:", res_lanc.json().get("mensagem"))

    # Verifica as 2 transações geradas
    cur.execute("SELECT id, descricao, valor, conta, status_rateio FROM transacoes WHERE descricao LIKE 'Supermercado Teste Split%'")
    trs_lanc = cur.fetchall()
    assert len(trs_lanc) == 2, f"Deveriam ser geradas 2 transações, mas vieram {len(trs_lanc)}"
    soma_trs = sum(float(t["valor"]) for t in trs_lanc)
    assert round(soma_trs, 2) == 100.0, f"Soma das saídas deve ser R$ 100,00, foi {soma_trs}"
    print(f"Lançamento de despesa comum dividido em 2 contas validado com perfeição: {[dict(t) for t in trs_lanc]}")

    # Limpeza do teste de lançamento
    cur.execute("DELETE FROM transacoes WHERE descricao LIKE 'Supermercado Teste Split%'")
    conn.commit()
    conn.close()

    print("=== TODOS OS TESTES PASSARAM COM 100% DE SUCESSO! ===")

if __name__ == "__main__":
    testar_split_drive_e_lancamentos()
