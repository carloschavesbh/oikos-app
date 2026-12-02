import subprocess
import urllib.request
import json
import websockets
import asyncio

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

async def test_compra_map():
    proc = subprocess.Popen([
        CHROME_PATH,
        "--headless=new",
        "--remote-debugging-port=9225",
        "--disable-gpu",
        "--window-size=1366,860",
        "http://127.0.0.1:8000/cartoes"
    ])
    try:
        await asyncio.sleep(2.5)
        req = urllib.request.urlopen("http://127.0.0.1:9225/json", timeout=5)
        tabs = json.loads(req.read().decode())
        ws_url = tabs[0]["webSocketDebuggerUrl"]

        async with websockets.connect(ws_url, max_size=50*1024*1024) as ws:
            await ws.send(json.dumps({"id": 1, "method": "Runtime.enable"}))
            await asyncio.sleep(1.0)

            eval_expr = """
            (() => {
                const keys = typeof COMPRAS_FATURA_MAP !== 'undefined' ? Object.keys(COMPRAS_FATURA_MAP) : 'undefined';
                let item21 = typeof COMPRAS_FATURA_MAP !== 'undefined' ? COMPRAS_FATURA_MAP['21'] : null;
                let drawerError = null;
                if (item21) {
                    try {
                        abrirDrawerEditarCompraDoItem(item21);
                    } catch(e) {
                        drawerError = { message: e.message, stack: e.stack };
                    }
                }
                const drawer = document.getElementById('drawer-editar-compra');
                const panel = document.getElementById('drawer-panel');
                return {
                    keys: keys,
                    item21: item21,
                    drawerError: drawerError,
                    drawerClasses: drawer ? drawer.className : 'no drawer',
                    panelClasses: panel ? panel.className : 'no panel'
                };
            })()
            """
            await ws.send(json.dumps({
                "id": 2,
                "method": "Runtime.evaluate",
                "params": {"expression": eval_expr, "returnByValue": True}
            }))

            while True:
                msg = await ws.recv()
                data = json.loads(msg)
                if data.get("id") == 2:
                    print("RESULTADO:", json.dumps(data, indent=2))
                    break

    finally:
        proc.terminate()
        try:
            proc.wait(timeout=3)
        except Exception:
            proc.kill()

if __name__ == "__main__":
    asyncio.run(test_compra_map())

