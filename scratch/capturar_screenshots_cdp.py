import asyncio
import json
import base64
import websockets
import urllib.request
import os
import subprocess
import time

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
ARTIFACT_DIR = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"

async def main():
    chrome_proc = subprocess.Popen([
        CHROME_PATH,
        "--headless=new",
        "--remote-debugging-port=9222",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--user-data-dir=" + os.path.join(os.environ.get("TEMP", "C:\\Temp"), "chrome_cdp_profile"),
        "about:blank"
    ])
    
    try:
        # Aguardar porta abrir
        ws_url = None
        for _ in range(20):
            try:
                res = urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=1)
                tabs = json.loads(res.read().decode())
                for t in tabs:
                    if t.get("type") == "page":
                        ws_url = t.get("webSocketDebuggerUrl")
                        break
                if ws_url:
                    break
            except Exception:
                await asyncio.sleep(0.5)

        if not ws_url:
            print("Não foi possível conectar ao Chrome CDP.")
            return

        async with websockets.connect(ws_url, max_size=50*1024*1024) as ws:
            # 1. Navegar para a tela de lançamentos
            print("Navegando para /lancamentos...")
            await ws.send(json.dumps({
                "id": 1,
                "method": "Page.navigate",
                "params": {"url": "http://127.0.0.1:8000/lancamentos"}
            }))
            await asyncio.sleep(2)

            # Viewport confortável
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

            # 2. Abrir o modal diretamente na aba 'cartao'
            print("Abrindo modal na aba cartao...")
            await ws.send(json.dumps({
                "id": 3,
                "method": "Runtime.evaluate",
                "params": {
                    "expression": """
                    (async () => {
                        await abrirModalTransacaoGlobal('cartao');
                        const inpDesc = document.getElementById('global-cartao-descricao');
                        if (inpDesc) inpDesc.value = 'Supermercado Mensal - Inter';
                        const inpSimp = document.getElementById('global-cartao-valor-simples');
                        if (inpSimp) {
                            inpSimp.value = '250,00';
                            calcularValoresAbaCartao('simples');
                        }
                    })();
                    """,
                    "awaitPromise": True
                }
            }))
            await asyncio.sleep(1.5)

            # Capturar screenshot 1: Aba Cartão Padrão
            print("Capturando screenshot_modal_aba_cartao.png...")
            await ws.send(json.dumps({
                "id": 4,
                "method": "Page.captureScreenshot",
                "params": {"format": "png"}
            }))
            while True:
                resp = await ws.recv()
                data = json.loads(resp)
                if data.get("id") == 4:
                    img_data = base64.b64decode(data["result"]["data"])
                    path1 = os.path.join(ARTIFACT_DIR, "screenshot_modal_aba_cartao.png")
                    with open(path1, "wb") as f:
                        f.write(img_data)
                    print(f"Salvo com sucesso: {path1}")
                    break

            # 3. Ativar o Toggle de Juros / Empréstimo e demonstrar cálculo bidirecional
            print("Ativando toggle de juros e calculando valores bidirecionais...")
            await ws.send(json.dumps({
                "id": 5,
                "method": "Runtime.evaluate",
                "params": {
                    "expression": """
                    (() => {
                        const toggle = document.getElementById('global-cartao-toggle-juros');
                        if (toggle && !toggle.checked) {
                            toggle.checked = true;
                            alternarToggleJurosCartao();
                        }
                        const inpDesc = document.getElementById('global-cartao-descricao');
                        if (inpDesc) inpDesc.value = 'Empréstimo Pix Emergencial';

                        const inpLiq = document.getElementById('global-cartao-valor-liquido');
                        if (inpLiq) inpLiq.value = '100,00';

                        const inpJur = document.getElementById('global-cartao-juros');
                        if (inpJur) inpJur.value = '14,25';

                        calcularValoresAbaCartao('juros');

                        // Seleciona 1x
                        const selParc = document.getElementById('global-cartao-parcelas');
                        if (selParc) selParc.value = '1';
                        calcularValoresAbaCartao();
                    })();
                    """
                }
            }))
            await asyncio.sleep(1.5)

            # Capturar screenshot 2: Aba Cartão com Juros e Crédito Casado
            print("Capturando screenshot_modal_aba_cartao_juros.png...")
            await ws.send(json.dumps({
                "id": 6,
                "method": "Page.captureScreenshot",
                "params": {"format": "png"}
            }))
            while True:
                resp = await ws.recv()
                data = json.loads(resp)
                if data.get("id") == 6:
                    img_data = base64.b64decode(data["result"]["data"])
                    path2 = os.path.join(ARTIFACT_DIR, "screenshot_modal_aba_cartao_juros.png")
                    with open(path2, "wb") as f:
                        f.write(img_data)
                    print(f"Salvo com sucesso: {path2}")
                    break

    finally:
        chrome_proc.terminate()
        try:
            chrome_proc.wait(timeout=3)
        except Exception:
            chrome_proc.kill()
        print("Chrome CDP finalizado.")

if __name__ == "__main__":
    asyncio.run(main())

