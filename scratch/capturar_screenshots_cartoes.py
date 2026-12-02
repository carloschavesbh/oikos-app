import asyncio
import json
import base64
import websockets
import urllib.request
import os

async def capture_cartoes_screenshots():
    # 1. Encontrar o WebSocket debugger URL do Chrome
    try:
        response = urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=5)
        tabs = json.loads(response.read().decode())
    except Exception as e:
        print(f"Erro ao conectar ao Chrome CDP: {e}")
        return

    # Procura uma aba já aberta ou a primeira página
    ws_url = None
    for tab in tabs:
        if tab.get("type") == "page":
            ws_url = tab.get("webSocketDebuggerUrl")
            break

    if not ws_url:
        print("Nenhuma aba aberta encontrada no Chrome CDP.")
        return

    output_dir = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"

    async with websockets.connect(ws_url, max_size=50*1024*1024) as ws:
        # 1. Navegar para http://127.0.0.1:8000/cartoes
        print("Navegando para /cartoes...")
        await ws.send(json.dumps({
            "id": 1,
            "method": "Page.navigate",
            "params": {"url": "http://127.0.0.1:8000/cartoes"}
        }))
        await asyncio.sleep(2)

        # Ajustar viewport para visualização desktop confortável
        await ws.send(json.dumps({
            "id": 2,
            "method": "Emulation.setDeviceMetricsOverride",
            "params": {
                "width": 1366,
                "height": 900,
                "deviceScaleFactor": 1,
                "mobile": False
            }
        }))
        await asyncio.sleep(1)

        # Screenshot 1: Tela de Cartões (WellHub Fixo, Botão Compacto, Legenda Fatura de Dezembro/2026)
        print("Capturando screenshot_cartoes_wellhub_fixo.png...")
        await ws.send(json.dumps({
            "id": 3,
            "method": "Page.captureScreenshot",
            "params": {"format": "png"}
        }))
        
        while True:
            resp = await ws.recv()
            data = json.loads(resp)
            if data.get("id") == 3:
                img_data = base64.b64decode(data["result"]["data"])
                path1 = os.path.join(output_dir, "screenshot_cartoes_wellhub_fixo.png")
                with open(path1, "wb") as f:
                    f.write(img_data)
                print(f"Salvo: {path1}")
                break

        # Abrir modal de edição do cartão
        print("Abrindo modal de edição de cartão...")
        await ws.send(json.dumps({
            "id": 4,
            "method": "Runtime.evaluate",
            "params": {
                "expression": "if (typeof abrirModalEditarCartao === 'function') { abrirModalEditarCartao(1, 'Cartão Inter Aparecida', 5000, 1, 10, '#ff7a00'); } else { document.querySelector('button[onclick*=\"abrirModalEditarCartao\"]')?.click(); }"
            }
        }))
        await asyncio.sleep(1)

        # Screenshot 2: Modal de edição de cartão aberto
        print("Capturando screenshot_cartoes_edicao_cor.png...")
        await ws.send(json.dumps({
            "id": 5,
            "method": "Page.captureScreenshot",
            "params": {"format": "png"}
        }))

        while True:
            resp = await ws.recv()
            data = json.loads(resp)
            if data.get("id") == 5:
                img_data = base64.b64decode(data["result"]["data"])
                path2 = os.path.join(output_dir, "screenshot_cartoes_edicao_cor.png")
                with open(path2, "wb") as f:
                    f.write(img_data)
                print(f"Salvo: {path2}")
                break

if __name__ == "__main__":
    asyncio.run(capture_cartoes_screenshots())

