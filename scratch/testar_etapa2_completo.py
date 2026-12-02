# -*- coding: utf-8 -*-
"""
Validação abrangente da Etapa 2 em banco temporário.
"""
import os
import sys
import shutil
import sqlite3

sys.path.insert(0, os.getcwd())
from fastapi.testclient import TestClient
import web_app
import objetivos_service
import patrimonio_service

def main():
    temp_db = "scratch/temp_test_etapa2.db"
    shutil.copyfile("financas_remodelacao.db", temp_db)
    
    os.environ["OIKOS_DB_PATH"] = temp_db
    web_app.DB_PATH = temp_db

    conn = sqlite3.connect(temp_db)
    objetivos_service.inicializar_tabelas_objetivos(conn)

    print("1. Testando CRUD de Objetivos...")
    # Criar objetivo de viagem
    novo_id = objetivos_service.criar_objetivo(conn, {
        "nome": "Viagem de Férias Família",
        "tipo": "viagem",
        "responsavel": "Família",
        "valor_alvo": 5000.00,
        "prazo": "2027-01-15",
        "prioridade": "alta",
        "observacoes": "Poupar para litoral",
        "cofrinho_id": 6 # Cofrinho Reserva
    })
    assert novo_id > 0, "Falha ao criar objetivo"

    # Listar objetivos
    objs = objetivos_service.listar_objetivos(conn)
    assert len(objs) == 1, f"Esperado 1 objetivo, obteve {len(objs)}"
    obj = objs[0]
    assert obj["nome"] == "Viagem de Férias Família"
    assert obj["valor_alvo"] == 5000.00
    assert obj["cofrinho_id"] == 6
    assert obj["falta_acumular"] == 5000.00 # saldo cofrinho é 0

    # Atualizar finalidade de cofrinho
    objetivos_service.atualizar_finalidade_cofrinho(conn, 1, "envelope")
    objetivos_service.atualizar_finalidade_cofrinho(conn, 6, "reserva_seguranca")
    cofrinhos = objetivos_service.listar_cofrinhos(conn)
    cof1 = next(c for c in cofrinhos if c["id"] == 1)
    cof6 = next(c for c in cofrinhos if c["id"] == 6)
    assert cof1["finalidade"] == "envelope"
    assert cof6["finalidade"] == "reserva_seguranca"

    # Testar integridade patrimonial (não pode ter alterado nada)
    resumo_patrimonio = patrimonio_service.obter_resumo_patrimonial(conn)
    assert resumo_patrimonio["total_ativos"] == 46189.47, f"Ativos alterados: {resumo_patrimonio['total_ativos']}"
    assert resumo_patrimonio["total_passivos"] == 2441.01, f"Passivos alterados: {resumo_patrimonio['total_passivos']}"
    assert resumo_patrimonio["patrimonio_liquido"] == 43748.46, f"PL alterado: {resumo_patrimonio['patrimonio_liquido']}"
    print("Integridade patrimonial preservada com sucesso!")

    conn.close()

    print("2. Testando rotas HTTP com TestClient...")
    client = TestClient(web_app.app)

    # GET /objetivos
    resp = client.get("/objetivos")
    assert resp.status_code == 200, f"Status code {resp.status_code}"
    html = resp.text
    assert "Objetivos Financeiros" in html
    assert "Viagem de Férias Família" in html
    assert "Finalidades dos Cofrinhos Cadastrados" in html
    assert "Envelope de Despesas" in html

    # POST /api/objetivos (novo)
    resp_post = client.post("/api/objetivos", json={
        "nome": "Comprar Notebook Novo",
        "tipo": "compra_bem",
        "responsavel": "Carlos",
        "valor_alvo": 3500.00,
        "prazo": "2026-12-31",
        "prioridade": "media"
    })
    assert resp_post.status_code == 200
    assert resp_post.json()["sucesso"] == True
    obj2_id = resp_post.json()["id"]

    # POST /api/objetivos/{id}/status (pausar)
    resp_st = client.post(f"/api/objetivos/{obj2_id}/status", json={"status": "pausado"})
    assert resp_st.status_code == 200
    assert resp_st.json()["sucesso"] == True

    # POST /api/cofrinhos/{id}/finalidade
    resp_fin = client.post("/api/cofrinhos/5/finalidade", json={"finalidade": "envelope"})
    assert resp_fin.status_code == 200
    assert resp_fin.json()["sucesso"] == True

    # GET /contas (validar se badge de finalidade aparece)
    resp_contas = client.get("/contas")
    assert resp_contas.status_code == 200
    assert "Envelope" in resp_contas.text

    # Validar todas as 11 rotas do aplicativo
    rotas = [
        "/",
        "/planejamento",
        "/lancamentos",
        "/contas",
        "/cartoes",
        "/pagaleve",
        "/motorista",
        "/missoes",
        "/objetivos",
        "/patrimonio",
        "/bens"
    ]
    for r in rotas:
        res = client.get(r)
        assert res.status_code == 200, f"Rota {r} falhou: {res.status_code}"

    print(f"Todas as {len(rotas)} rotas responderam 200 OK com sucesso!")

    if os.path.exists(temp_db):
        os.remove(temp_db)
    print("Teste da Etapa 2 concluído com 100% de sucesso!")

if __name__ == "__main__":
    main()

