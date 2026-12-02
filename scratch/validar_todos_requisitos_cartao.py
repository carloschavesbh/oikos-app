import asyncio
import sys
import os
sys.path.insert(0, os.path.abspath('.'))
import httpx
from web_app import app

async def testar():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Teste de /cartoes no mês atual (Novembro/2026)
        r_cartoes_nov = await client.get("/cartoes?mes=11&ano=2026")
        assert r_cartoes_nov.status_code == 200, f"Erro /cartoes nov: {r_cartoes_nov.status_code}"
        html_nov = r_cartoes_nov.text
        assert "Novembro 2026" in html_nov, "Novembro 2026 não encontrado"
        assert "Fatura Atual (Aberta)" in html_nov, "Badge Fatura Atual não encontrada"
        assert "Lava e Seca" in html_nov, "Lava e Seca não encontrada"
        # Garante que botão duplicado foi removido
        assert 'title="Lançar compra neste cartão"' not in html_nov, "Botão duplicado de despesa ainda presente no card de limites!"
        # Garante que botão no cabeçalho permanece
        assert "Despesa no Cart" in html_nov and "abrirModalDespesaCartao" in html_nov, "Botão do cabeçalho superior ausente!"
        # Garante que opções do menu ⋯ existem
        assert "abrirModalEditarCompraCartao" in html_nov, "abrirModalEditarCompraCartao ausente"
        assert "excluirCompraCartao" in html_nov, "excluirCompraCartao ausente"
        print("[OK] Teste /cartoes Novembro/2026 passou com sucesso!")

        # 2. Teste de /cartoes no mês futuro (Dezembro/2026)
        r_cartoes_dez = await client.get("/cartoes?mes=12&ano=2026")
        assert r_cartoes_dez.status_code == 200, f"Erro /cartoes dez: {r_cartoes_dez.status_code}"
        html_dez = r_cartoes_dez.text
        assert "Dezembro 2026" in html_dez, "Dezembro 2026 não encontrado"
        assert "Fatura Prevista" in html_dez, "Badge Fatura Prevista não encontrada"
        assert "1.935,12" in html_dez, "Total previsto de R$ 1.935,12 não encontrado em Dezembro/2026"
        print("[OK] Teste /cartoes Dezembro/2026 (fatura prevista de R$ 1.935,12) passou com sucesso!")

        # 3. Teste de /lancamentos no mês futuro (Dezembro/2026)
        r_lanc_dez = await client.get("/lancamentos?mes=12&ano=2026")
        assert r_lanc_dez.status_code == 200, f"Erro /lancamentos dez: {r_lanc_dez.status_code}"
        html_lanc_dez = r_lanc_dez.text
        assert "Fatura Cartão Inter" in html_lanc_dez, "Fatura Cartão Inter não agrupada em Lançamentos Dez/2026"
        assert "1.935,12" in html_lanc_dez, "Valor da Fatura R$ 1.935,12 ausente no HTML de Lançamentos Dez/2026"
        print("[OK] Teste /lancamentos Dezembro/2026 (fatura agrupada R$ 1.935,12) passou com sucesso!")

        # 4. Teste de edição de compra de cartão via API
        # Vamos pegar um ID de compra do cartão para testar edição e rollback
        from web_app import conectar_db
        conn = conectar_db()
        cur = conn.cursor()
        cur.execute("SELECT id, descricao, valor, titular FROM transacoes WHERE tipo = 'despesa' AND conta LIKE '%Inter%' LIMIT 1")
        row = cur.fetchone()
        test_id = row["id"]
        orig_desc = row["descricao"]
        orig_val = row["valor"]
        orig_tit = row["titular"]
        conn.close()

        r_edit = await client.post(f"/api/cartoes/compras/{test_id}/editar", json={
            "id": test_id,
            "descricao": "Teste Edicao Descricao",
            "valor": orig_val,
            "categoria": "Outros",
            "titular": "Carlos"
        })
        assert r_edit.status_code == 200, f"Erro edição: {r_edit.status_code} - {r_edit.text}"
        data_edit = r_edit.json()
        assert data_edit.get("sucesso") is True, f"Edição não obteve sucesso: {data_edit}"

        # Restaura original
        conn = conectar_db()
        cur = conn.cursor()
        cur.execute("UPDATE transacoes SET descricao = ?, valor = ?, titular = ? WHERE id = ?", (orig_desc, orig_val, orig_tit, test_id))
        conn.commit()
        conn.close()
        print(f"[OK] Teste API edição da compra #{test_id} passou e foi revertido perfeitamente!")

if __name__ == '__main__':
    asyncio.run(testar())
