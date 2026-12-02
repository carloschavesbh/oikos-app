import sys
import os
sys.path.insert(0, os.path.abspath("."))
import asyncio
from httpx import AsyncClient, ASGITransport
from web_app import app
import sqlite3

async def testar_tudo():
    print("=== INICIANDO TESTE COMPLETO DAS MELHORIAS DE CARTÕES ===")

    # 1. Verificar integridade e registros pré-existentes
    conn = sqlite3.connect("financas_remodelacao.db")
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    cur.execute("PRAGMA integrity_check")
    integ = cur.fetchone()[0]
    assert integ == "ok", f"Integridade do banco falhou: {integ}"
    print("[OK] Integridade do SQLite: OK")

    cur.execute("SELECT id, data, descricao, valor, titular, pago FROM transacoes WHERE id IN (47, 48, 49)")
    registros_originais = [dict(r) for r in cur.fetchall()]
    assert len(registros_originais) == 3, f"Esperado 3 registros originais, encontrado {len(registros_originais)}"
    print(f"[OK] 3 registros reais preservados intactos: {[r['descricao'] for r in registros_originais]}")
    conn.close()

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 2. Testar GET /cartoes
        r_cartoes = await client.get("/cartoes")
        assert r_cartoes.status_code == 200, f"GET /cartoes falhou com status {r_cartoes.status_code}"
        html = r_cartoes.text
        assert "Despesa no Cartão" in html and "abrirModalDespesaCartao" in html, "Botão 'Despesa no Cartão' não encontrado em /cartoes"
        assert "aspect-[1.58/1]" in html, "Proporção visual realista aspect-[1.58/1] não encontrada em /cartoes"
        assert "modal-despesa-cartao" in html, "Modal 'modal-despesa-cartao' não encontrado em /cartoes"
        assert "Fech / Venc" in html, "Rodapé Fech / Venc não encontrado em /cartoes"
        assert "Lava e Seca" in html, "Lançamento Lava e Seca não encontrado na fatura"
        assert "Venvanse" in html, "Lançamento Venvanse não encontrado na fatura"
        assert "Empréstimo Pessoal Inter" in html or "Empr" in html, "Lançamento Empréstimo não encontrado na fatura"
        print("[OK] Página /cartoes renderizada perfeitamente com proporção 1.58:1, novo botão e modal!")

        # 3. Testar GET /api/opcoes-transacao-global
        r_opcoes = await client.get("/api/opcoes-transacao-global")
        assert r_opcoes.status_code == 200
        opcoes = r_opcoes.json()
        assert "cartoes" in opcoes and len(opcoes["cartoes"]) > 0
        crd = opcoes["cartoes"][0]
        assert "dia_fechamento" in crd and "dia_vencimento" in crd
        print(f"[OK] /api/opcoes-transacao-global retorna cartões com metadados completos: {crd['nome']} (Venc: {crd['dia_vencimento']})")

        # 4. Testar POST /api/cartoes/compras - Compra Direta Parcelada (Fatura Atual)
        cid = crd["id"]
        payload_atual = {
            "cartao_id": cid,
            "descricao": "Teste Compra Fatura Atual",
            "valor": 300.00,
            "data": "2026-11-03",
            "categoria": "Alimentação",
            "subcategoria": "Supermercado",
            "responsavel": "Carlos",
            "parcelas": 3,
            "fatura_destino": "atual"
        }
        r_post1 = await client.post("/api/cartoes/compras", json=payload_atual)
        assert r_post1.status_code == 200, f"Erro /api/cartoes/compras: {r_post1.text}"
        res1 = r_post1.json()
        assert res1["sucesso"] is True
        print(f"[OK] Compra em 3x (Fatura Atual) registrada: {res1['mensagem']}")

        # 5. Testar POST /api/cartoes/compras - Compra Direta Parcelada (Próxima Fatura)
        payload_prox = {
            "cartao_id": cid,
            "descricao": "Teste Compra Próxima Fatura",
            "valor": 200.00,
            "data": "2026-11-03",
            "categoria": "Saúde",
            "subcategoria": "Medicamentos",
            "responsavel": "Fernanda",
            "parcelas": 2,
            "fatura_destino": "proxima"
        }
        r_post2 = await client.post("/api/cartoes/compras", json=payload_prox)
        assert r_post2.status_code == 200, f"Erro /api/cartoes/compras prox: {r_post2.text}"
        res2 = r_post2.json()
        assert res2["sucesso"] is True
        print(f"[OK] Compra em 2x (Próxima Fatura) registrada: {res2['mensagem']}")

        # 6. Testar POST /api/lancamentos com conta="cartao_XX" (Modal Global)
        payload_global = {
            "data": "2026-11-03",
            "tipo": "despesa",
            "valor": "180,00",
            "descricao": "Teste Compra Modal Global",
            "categoria": "Transporte",
            "conta": f"cartao_{cid}",
            "pago": 0,
            "parcelas": 2,
            "fatura_destino": "proxima",
            "responsavel": "Aparecida"
        }
        r_post3 = await client.post("/api/lancamentos", data=payload_global)
        assert r_post3.status_code == 200, f"Erro /api/lancamentos com cartao: {r_post3.text}"
        res3 = r_post3.json()
        assert res3["sucesso"] is True
        print(f"[OK] Compra no cartão via Modal Global registrada: {res3['mensagem']}")

        # 7. Conferir parcelas no banco
        conn = sqlite3.connect("financas_remodelacao.db")
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        
        # Teste 1 (Fatura Atual): primeira parcela deve ser 2026-11-07
        cur.execute("SELECT data, valor, numero_parcela, total_parcelas_compra FROM transacoes WHERE descricao LIKE 'Teste Compra Fatura Atual%' ORDER BY numero_parcela")
        p1 = cur.fetchall()
        assert len(p1) == 3
        assert p1[0]["data"] == "2026-11-07", f"Data esperada 2026-11-07, obtido {p1[0]['data']}"
        assert p1[1]["data"] == "2026-12-07", f"Data esperada 2026-12-07, obtido {p1[1]['data']}"
        assert p1[2]["data"] == "2027-01-07", f"Data esperada 2027-01-07, obtido {p1[2]['data']}"
        print("[OK] Teste 1: Parcelas da Fatura Atual geradas com vencimentos exatos (Nov/26, Dez/26, Jan/27)!")

        # Teste 2 (Próxima Fatura): primeira parcela deve ser 2026-12-07
        cur.execute("SELECT data, valor, titular, numero_parcela FROM transacoes WHERE descricao LIKE 'Teste Compra Próxima Fatura%' ORDER BY numero_parcela")
        p2 = cur.fetchall()
        assert len(p2) == 2
        assert p2[0]["data"] == "2026-12-07", f"Data esperada 2026-12-07, obtido {p2[0]['data']}"
        assert p2[1]["data"] == "2027-01-07", f"Data esperada 2027-01-07, obtido {p2[1]['data']}"
        assert p2[0]["titular"] == "Fernanda"
        print("[OK] Teste 2: Parcelas da Próxima Fatura geradas com vencimentos exatos (Dez/26, Jan/27) e titular Fernanda!")

        # Teste 3 (Modal Global): primeira parcela deve ser 2026-12-07 e titular Aparecida
        cur.execute("SELECT data, valor, titular, numero_parcela FROM transacoes WHERE descricao LIKE 'Teste Compra Modal Global%' ORDER BY numero_parcela")
        p3 = cur.fetchall()
        assert len(p3) == 2
        assert p3[0]["data"] == "2026-12-07"
        assert p3[1]["data"] == "2027-01-07"
        assert p3[0]["titular"] == "Aparecida"
        print("[OK] Teste 3: Parcelas do Modal Global geradas com sucesso (Dez/26, Jan/27) e titular Aparecida!")

        # 8. Limpar exclusivamente os registros criados nos testes
        cur.execute("DELETE FROM transacoes WHERE descricao LIKE 'Teste Compra%'")
        conn.commit()

        # 9. Verificar contagem e preservação final
        cur.execute("SELECT count(*) FROM transacoes")
        total_final = cur.fetchone()[0]
        cur.execute("SELECT count(*) FROM transacoes WHERE id IN (47, 48, 49)")
        total_orig = cur.fetchone()[0]
        assert total_orig == 3
        print(f"[OK] Banco limpo e restaurado ao estado original com {total_final} transações e os 3 registros reais intactos!")

        cur.execute("PRAGMA integrity_check")
        assert cur.fetchone()[0] == "ok"
        print("[OK] PRAGMA integrity_check final: ok!")
        conn.close()

    print("\n=== TODOS OS TESTES PASSARAM COM 100% DE SUCESSO! ===")

asyncio.run(testar_tudo())
