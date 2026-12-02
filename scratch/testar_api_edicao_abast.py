import asyncio
import sys
import os
sys.path.insert(0, os.path.abspath('.'))
import httpx
from web_app import app, conectar_db

async def testar_edicao():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url='http://test') as client:
        # Pega estado antes da alteração
        r_antes = await client.get('/drive?filtro=hoje')
        assert r_antes.status_code == 200

        # Altera data de 04/11 para 02/11
        resp = await client.post('/api/drive/abastecimentos/8', data={
            "data": "2026-11-02",
            "posto": "Posto Calango Tango",
            "combustivel": "Etanol",
            "litros": "6.68",
            "valor_pago": "27.00",
            "valor_bomba": "30.00",
            "desconto": "3.00",
            "app_desconto": "99 Abastece",
            "conta": "Mercado Pago",
            "hodometro": "187755",
            "observacao": "Economia via 99 Abastece"
        })
        print('Status edicao:', resp.status_code)
        data = resp.json()
        print('Sucesso:', data.get('sucesso'))
        assert data.get('sucesso') is True, f"Erro: {data}"

        pd = data.get('periodos_dados')
        print("Métricas Hoje com abastecimento em 02/11:")
        print("Hoje abast_real:", pd['hoje']['abastecido_real'])
        print("Hoje caixa_liquido:", pd['hoje']['caixa_liquido'])
        print("Semana abast_real:", pd['semana']['abastecido_real'])
        print("Mês abast_real:", pd['mes']['abastecido_real'])

        assert pd['hoje']['abastecido_real'] == 0.0, f"Deveria ser 0.0 em hoje, mas foi {pd['hoje']['abastecido_real']}"
        assert pd['semana']['abastecido_real'] >= 27.0, "Deveria somar na semana!"
        assert pd['mes']['abastecido_real'] >= 27.0, "Deveria somar no mês!"

        print("[OK] Teste de alteração de 04/11 para 02/11 validado com sucesso!")

asyncio.run(testar_edicao())

