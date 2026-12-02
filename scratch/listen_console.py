import asyncio
import json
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
        "about:blank"
    ])
    try:
        await asyncio.sleep(1)
        res = urllib.request.urlopen("http://127.0.0.1:9222/json")
        tabs = json.loads(res.read().decode())
        ws_url = tabs[0]["webSocketDebuggerUrl"]

        async with websockets.connect(ws_url, max_size=50*1024*1024) as ws:
            await ws.send(json.dumps({"id": 1, "method": "Page.enable"}))
            await ws.send(json.dumps({"id": 2, "method": "Console.enable"}))
            await ws.send(json.dumps({"id": 3, "method": "Runtime.enable"}))
            
            await ws.send(json.dumps({"id": 4, "method": "Page.navigate", "params": {"url": "http://127.0.0.1:8000/lancamentos"}}))

            # Escutar mensagens por 3 segundos
            start = asyncio.get_event_loop().time()
            while asyncio.get_event_loop().time() - start < 3:
                try:
                    resp = await asyncio.wait_for(ws.recv(), timeout=0.5)
                    data = json.loads(resp)
                    if "Runtime.exceptionThrown" in data.get("method", "") or "Console.messageAdded" in data.get("method", ""):
                        print("Console/Exception:", data)
                except asyncio.TimeoutError:
                    pass

    finally:
        chrome_proc.terminate()

if __name__ == "__main__":
    asyncio.run(main())

