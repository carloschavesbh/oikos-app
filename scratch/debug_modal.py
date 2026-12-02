import asyncio
import json
import base64
import websockets
import urllib.request
import os
import subprocess

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

async def main():
    chrome_proc = subprocess.Popen([
        CHROME_PATH,
        "--headless=new",
        "--remote-debugging-port=9222",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        "--user-data-dir=" + os.path.join(os.environ.get("TEMP", "C:\\Temp"), "chrome_cdp_profile_test"),
        "about:blank"
    ])
    
    try:
        await asyncio.sleep(1)
        res = urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=2)
        tabs = json.loads(res.read().decode())
        ws_url = tabs[0]["webSocketDebuggerUrl"]

        async with websockets.connect(ws_url, max_size=50*1024*1024) as ws:
            await ws.send(json.dumps({
                "id": 1,
                "method": "Page.navigate",
                "params": {"url": "http://127.0.0.1:8000/lancamentos"}
            }))
            await asyncio.sleep(2)

            # Avaliar typeof abrirModalTransacaoGlobal
            await ws.send(json.dumps({
                "id": 2,
                "method": "Runtime.evaluate",
                "params": {
                    "expression": "typeof abrirModalTransacaoGlobal"
                }
            }))
            resp2 = await ws.recv()
            print("typeof abrirModalTransacaoGlobal:", resp2)

            # Executar e ver se dá erro
            await ws.send(json.dumps({
                "id": 3,
                "method": "Runtime.evaluate",
                "params": {
                    "expression": """
                    (async () => {
                        try {
                            await abrirModalTransacaoGlobal('cartao');
                            const m = document.getElementById('modal-transacao-global');
                            return {
                                modalFound: !!m,
                                isHidden: m ? m.classList.contains('hidden') : null,
                                abaCartaoVisible: !document.getElementById('painel-modal-cartao').classList.contains('hidden'),
                                cartoesOptions: document.getElementById('global-cartao-id')?.options.length
                            };
                        } catch(e) {
                            return { error: e.toString(), stack: e.stack };
                        }
                    })()
                    """,
                    "awaitPromise": True,
                    "returnByValue": True
                }
            }))
            resp3 = await ws.recv()
            print("Resultado abrirModalTransacaoGlobal:", resp3)

    finally:
        chrome_proc.terminate()

if __name__ == "__main__":
    asyncio.run(main())

