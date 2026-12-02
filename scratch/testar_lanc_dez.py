import sys
import os
sys.path.insert(0, os.path.abspath("."))
import asyncio
from httpx import AsyncClient, ASGITransport
from web_app import app

async def testar_lancamentos_dez():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        r = await client.get("/lancamentos?mes=12&ano=2026")
        assert r.status_code == 200
        html = r.text
        print("Tamanho HTML Dez/2026:", len(html))
        # Verificar se Fatura Cartão Inter Aparecida aparece
        if "Fatura Cartão Inter Aparecida" in html or "Fatura Cart" in html:
            print("[OK] Fatura do Cartão agrupada encontrada no HTML de Dezembro/2026!")
        else:
            print("[AVISO] Fatura Cartão Inter Aparecida não encontrada com esse texto exato.")

        # Verificar se os R$ 1.935,12 aparecem
        if "1.935,12" in html:
            print("[OK] Valor R$ 1.935,12 da fatura encontrado no HTML de Dezembro/2026!")
        else:
            print("[AVISO] R$ 1.935,12 não encontrado no HTML de Dezembro/2026.")

asyncio.run(testar_lancamentos_dez())

