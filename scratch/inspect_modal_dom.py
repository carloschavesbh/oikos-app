import asyncio
import json
import websockets
import urllib.request
import os
import subprocess

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

async def send_cmd(ws, msg_id, method, params=None):
    payload = {"id": msg_id, "method": method}
    if params:
        payload["params"] = params
    await ws.send(json.dumps(payload))
    while True:
        resp = await ws.recv()
        data = json.loads(resp)
        if data.get("id") == msg_id:
            return data

async def main():
    profile_dir = os.path.join(os.environ.get("TEMP", "C:\\Temp"), "chrome_cdp_profile_inspect")
    chrome_proc = subprocess.Popen([
        CHROME_PATH,
        "--headless=new",
        "--remote-debugging-port=9222",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        f"--user-data-dir={profile_dir}",
        "http://127.0.0.1:8000/lancamentos"
    ])
    
    try:
        await asyncio.sleep(2)
        res = urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=3)
        tabs = json.loads(res.read().decode())
        ws_url = tabs[0]["webSocketDebuggerUrl"]

        async with websockets.connect(ws_url, max_size=50*1024*1024) as ws:
            # Chama abrirModalTransacaoGlobal
            info = await send_cmd(ws, 1, "Runtime.evaluate", {
                "expression": """
                (async () => {
                    const m = document.getElementById('modal-transacao-global');
                    if (!m) return 'modal-transacao-global NAO ENCONTRADO NO DOM';
                    const antesClasses = m.className;
                    await abrirModalTransacaoGlobal('cartao');
                    const depoisClasses = m.className;
                    const style = window.getComputedStyle(m);
                    return {
                        antesClasses: antesClasses,
                        depoisClasses: depoisClasses,
                        display: style.display,
                        zIndex: style.zIndex,
                        visibility: style.visibility,
                        opacity: style.opacity
                    };
                })()
                """,
                "awaitPromise": True,
                "returnByValue": True
            })
            print("Modal Info:", info.get("result", {}).get("result", {}).get("value"))

    finally:
        chrome_proc.terminate()

if __name__ == "__main__":
    asyncio.run(main())

