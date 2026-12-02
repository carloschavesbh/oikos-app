import subprocess
import urllib.request
import json
import websockets
import asyncio

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

async def debug_click():
    proc = subprocess.Popen([
        CHROME_PATH,
        "--headless=new",
        "--remote-debugging-port=9224",
        "--disable-gpu",
        "--window-size=1366,860",
        "http://127.0.0.1:8000/cartoes"
    ])
    try:
        await asyncio.sleep(2.5)
        req = urllib.request.urlopen("http://127.0.0.1:9224/json", timeout=5)
        tabs = json.loads(req.read().decode())
        ws_url = tabs[0]["webSocketDebuggerUrl"]

        async with websockets.connect(ws_url, max_size=50*1024*1024) as ws:
            # Habilitar captura de console e erros
            await ws.send(json.dumps({"id": 1, "method": "Runtime.enable"}))
            await ws.send(json.dumps({"id": 2, "method": "Console.enable"}))

            await asyncio.sleep(1.0)

            # Executar diretamente abrirEdicaoCompraCartao(21) e ver o retorno e erros
            eval_expr = """
            (() => {
                try {
                    const fnExists = typeof window.abrirEdicaoCompraCartao;
                    console.log('Tipo de window.abrirEdicaoCompraCartao:', fnExists);
                    if (fnExists === 'function') {
                        window.abrirEdicaoCompraCartao(21);
                        const drawer = document.getElementById('drawer-editar-compra');
                        const panel = document.getElementById('drawer-panel');
                        return {
                            fnExists: true,
                            drawerClasses: drawer ? drawer.className : 'no drawer',
                            drawerOpacity: drawer ? drawer.style.opacity : '',
                            panelClasses: panel ? panel.className : 'no panel',
                            panelTransform: panel ? panel.style.transform : ''
                        };
                    }
                    return { fnExists: false };
                } catch(e) {
                    return { error: e.toString(), stack: e.stack };
                }
            })()
            """
            await ws.send(json.dumps({
                "id": 3,
                "method": "Runtime.evaluate",
                "params": {"expression": eval_expr, "returnByValue": True}
            }))

            while True:
                msg = await ws.recv()
                data = json.loads(msg)
                print("CDP Message:", data)
                if data.get("id") == 3:
                    break

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except Exception:
            proc.kill()

if __name__ == "__main__":
    asyncio.run(debug_click())

