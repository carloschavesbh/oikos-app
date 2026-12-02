import subprocess
import urllib.request
import json
import websockets
import asyncio
import base64
import os

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
ARTIFACT_DIR = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"

async def test_real_click_and_capture():
    proc = subprocess.Popen([
        CHROME_PATH,
        "--headless=new",
        "--remote-debugging-port=9226",
        "--disable-gpu",
        "--window-size=1366,860",
        "http://127.0.0.1:8000/cartoes"
    ])
    try:
        await asyncio.sleep(2.5)
        req = urllib.request.urlopen("http://127.0.0.1:9226/json", timeout=5)
        tabs = json.loads(req.read().decode())
        ws_url = tabs[0]["webSocketDebuggerUrl"]

        async with websockets.connect(ws_url, max_size=50*1024*1024) as ws:
            await ws.send(json.dumps({"id": 1, "method": "Runtime.enable"}))
            await asyncio.sleep(1.5)

            # Clicar na linha da TR do WellHub Júnior
            print("Executando clique na TR data-id='21'...")
            click_eval = """
            (() => {
                const tr = document.querySelector('tr[data-id="21"]');
                if (tr) {
                    tr.click();
                    return { clicked: true, id: 21 };
                }
                return { clicked: false };
            })()
            """
            await ws.send(json.dumps({
                "id": 2,
                "method": "Runtime.evaluate",
                "params": {"expression": click_eval, "returnByValue": True}
            }))
            resp2 = await ws.recv()
            print("Clique na linha:", resp2)

            # Aguardar animação suave do drawer
            await asyncio.sleep(0.8)

            # Capturar screenshot do drawer aberto após o clique na linha
            await ws.send(json.dumps({
                "id": 3,
                "method": "Page.captureScreenshot",
                "params": {"format": "png"}
            }))

            while True:
                msg = await ws.recv()
                data = json.loads(msg)
                if data.get("id") == 3:
                    img_data = base64.b64decode(data["result"]["data"])
                    path_out = os.path.join(ARTIFACT_DIR, "screenshot_cartoes_clique_real_linha.png")
                    with open(path_out, "wb") as f:
                        f.write(img_data)
                    print(f"Salvo screenshot_cartoes_clique_real_linha.png: {len(img_data)} bytes")
                    break

            # Fechar drawer
            await ws.send(json.dumps({
                "id": 4,
                "method": "Runtime.evaluate",
                "params": {"expression": "fecharDrawerEditarCompra()"}
            }))
            await asyncio.sleep(0.5)

            # Agora clicar no botão ⋯
            print("Executando clique no botão ⋯...")
            click_btn_eval = """
            (() => {
                const btn = document.querySelector('tr[data-id="21"] button[title="Editar compra"]');
                if (btn) {
                    btn.click();
                    return { clicked: true, btn: true };
                }
                return { clicked: false };
            })()
            """
            await ws.send(json.dumps({
                "id": 5,
                "method": "Runtime.evaluate",
                "params": {"expression": click_btn_eval, "returnByValue": True}
            }))
            resp5 = await ws.recv()
            print("Clique no botão ⋯:", resp5)

            await asyncio.sleep(0.8)

            # Capturar screenshot do drawer aberto após o clique no botão ⋯
            await ws.send(json.dumps({
                "id": 6,
                "method": "Page.captureScreenshot",
                "params": {"format": "png"}
            }))

            while True:
                msg = await ws.recv()
                data = json.loads(msg)
                if data.get("id") == 6:
                    img_data = base64.b64decode(data["result"]["data"])
                    path_out2 = os.path.join(ARTIFACT_DIR, "screenshot_cartoes_clique_real_botao_pontos.png")
                    with open(path_out2, "wb") as f:
                        f.write(img_data)
                    print(f"Salvo screenshot_cartoes_clique_real_botao_pontos.png: {len(img_data)} bytes")
                    break

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except Exception:
            proc.kill()

if __name__ == "__main__":
    asyncio.run(test_real_click_and_capture())
