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
    chrome_proc = subprocess.Popen([
        CHROME_PATH,
        "--headless=new",
        "--remote-debugging-port=9222",
        "--disable-gpu",
        "about:blank"
    ])
    try:
        await asyncio.sleep(1)
        res = urllib.request.urlopen("http://127.0.0.1:9222/json")
        tabs = json.loads(res.read().decode())
        ws_url = tabs[0]["webSocketDebuggerUrl"]

        async with websockets.connect(ws_url, max_size=50*1024*1024) as ws:
            await send_cmd(ws, 1, "Page.enable")
            await send_cmd(ws, 2, "Page.navigate", {"url": "http://127.0.0.1:8000/lancamentos"})
            await asyncio.sleep(2)
            
            res_eval = await send_cmd(ws, 3, "Runtime.evaluate", {
                "expression": """
                ({
                    url: window.location.href,
                    modalExists: !!document.getElementById('modal-transacao-global'),
                    cartaoTabExists: !!document.getElementById('tab-global-cartao'),
                    painelCartaoExists: !!document.getElementById('painel-modal-cartao')
                })
                """,
                "returnByValue": True
            })
            print("Eval result:", res_eval.get("result", {}).get("result", {}).get("value"))
    finally:
        chrome_proc.terminate()

if __name__ == "__main__":
    asyncio.run(main())

