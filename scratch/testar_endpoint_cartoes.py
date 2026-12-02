import sys
import os
sys.path.insert(0, os.path.abspath("."))
import asyncio
from httpx import AsyncClient, ASGITransport
from web_app import app
import sqlite3

async def testar():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        # 1. Testar opções globais
        r_opcoes = await client.get("/api/opcoes-transacao-global")
        print("Status /api/opcoes-transacao-global:", r_opcoes.status_code)
        data_opcoes = r_opcoes.json()
        print("Cartões retornados:", [c["nome"] for c in data_opcoes.get("cartoes", [])])
        if data_opcoes.get("cartoes"):
            print("Detalhe do 1º cartão:", data_opcoes["cartoes"][0])

        # 2. Testar criação de compra no cartão (simulação)
        conn = sqlite3.connect("financas_remodelacao.db")
        cur = conn.cursor()
        cur.execute("SELECT id FROM cartoes LIMIT 1")
        row = cur.fetchone()
        cid = row[0]
        conn.close()

        payload = {
            "cartao_id": cid,
            "descricao": "Teste Automatizado Compra",
            "valor": 150.00,
            "data": "2026-11-03",
            "categoria": "Alimentação",
            "subcategoria": "Supermercado",
            "responsavel": "Carlos",
            "parcelas": 3,
            "fatura_destino": "atual"
        }

        r_compra = await client.post("/api/cartoes/compras", json=payload)
        print("Status /api/cartoes/compras:", r_compra.status_code)
        print("Resposta /api/cartoes/compras:", r_compra.json())

        # Verificar se as 3 parcelas foram criadas
        conn = sqlite3.connect("financas_remodelacao.db")
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT id, data, descricao, valor, titular, numero_parcela, total_parcelas_compra FROM transacoes WHERE descricao LIKE 'Teste Automatizado Compra%' ORDER BY id")
        rows = cur.fetchall()
        print(f"Total de parcelas criadas: {len(rows)}")
        for r in rows:
            print(" ->", dict(r))

        # Limpar o teste automatizado para não poluir o banco
        cur.execute("DELETE FROM transacoes WHERE descricao LIKE 'Teste Automatizado Compra%'")
        conn.commit()
        conn.close()
        print("Limpeza do teste concluída!")

asyncio.run(testar())
