import asyncio
import sys
import os
sys.path.insert(0, os.path.abspath('.'))
import httpx
from web_app import app, conectar_db

async def testar_exclusao():
    # Cria uma compra temporária de teste
    conn = conectar_db()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO transacoes (data, descricao, valor, categoria, conta, tipo, pago)
        VALUES ('2026-11-20', 'Compra Teste Temporaria Excluir', 50.0, 'Outros', 'Cartão Inter', 'despesa', 0)
    """)
    temp_id = cur.lastrowid
    conn.commit()
    conn.close()

    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.post(f"/api/cartoes/compras/{temp_id}/excluir", json={"id": temp_id, "excluir_futuras": False})
        assert resp.status_code == 200, f"Erro status: {resp.status_code}"
        data = resp.json()
        assert data.get("sucesso") is True, f"Erro exclusão: {data}"

        # Verifica se realmente foi excluída do banco
        conn = conectar_db()
        cur = conn.cursor()
        cur.execute("SELECT id FROM transacoes WHERE id = ?", (temp_id,))
        row = cur.fetchone()
        conn.close()
        assert row is None, "Compra temporária ainda encontrada no banco!"
        print(f"[OK] Teste de exclusão da compra #{temp_id} executado e verificado com sucesso!")

if __name__ == '__main__':
    asyncio.run(testar_exclusao())

