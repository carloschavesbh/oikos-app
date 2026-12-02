import asyncio
import json
import base64
import websockets
import urllib.request
import os
import subprocess

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
ARTIFACT_DIR = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"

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
    profile_dir = os.path.join(os.environ.get("TEMP", "C:\\Temp"), "chrome_cdp_profile_correto")
    chrome_proc = subprocess.Popen([
        CHROME_PATH,
        "--headless=new",
        "--remote-debugging-port=9222",
        "--disable-gpu",
        "--no-first-run",
        "--no-default-browser-check",
        f"--user-data-dir={profile_dir}",
        "about:blank"
    ])
    
    try:
        await asyncio.sleep(1.5)
        res = urllib.request.urlopen("http://127.0.0.1:9222/json", timeout=3)
        tabs = json.loads(res.read().decode())
        ws_url = tabs[0]["webSocketDebuggerUrl"]

        async with websockets.connect(ws_url, max_size=50*1024*1024) as ws:
            # Habilitar Page e DOM
            await send_cmd(ws, 1, "Page.enable")
            
            # Ajustar Viewport
            await send_cmd(ws, 2, "Emulation.setDeviceMetricsOverride", {
                "width": 1366,
                "height": 920,
                "deviceScaleFactor": 1,
                "mobile": False
            })

            # Navegar para /lancamentos
            print("Navegando...")
            await send_cmd(ws, 3, "Page.navigate", {"url": "http://127.0.0.1:8000/lancamentos"})
            
            # Aguardar carregar
            await asyncio.sleep(3)

            # Verificar se a função existe
            check = await send_cmd(ws, 4, "Runtime.evaluate", {
                "expression": "typeof abrirModalTransacaoGlobal",
                "returnByValue": True
            })
            print("Status abrirModalTransacaoGlobal:", check.get("result", {}).get("result", {}).get("value"))

            # Abrir modal na aba 'cartao'
            print("Abrindo modal na aba cartao...")
            res_open = await send_cmd(ws, 5, "Runtime.evaluate", {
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
                    return {
                        aberto: !document.getElementById('modal-transacao-global').classList.contains('hidden'),
                        cartaoAtivo: !document.getElementById('painel-modal-cartao').classList.contains('hidden')
                    };
                })()
                """,
                "awaitPromise": True,
                "returnByValue": True
            })
            print("Resultado abertura modal:", res_open.get("result", {}).get("result", {}).get("value"))
            await asyncio.sleep(1)

            # Screenshot 1: Aba Cartao Padrão
            print("Tirando Screenshot 1: screenshot_modal_aba_cartao.png...")
            shot1 = await send_cmd(ws, 6, "Page.captureScreenshot", {"format": "png"})
            img1 = base64.b64decode(shot1["result"]["data"])
            path1 = os.path.join(ARTIFACT_DIR, "screenshot_modal_aba_cartao.png")
            with open(path1, "wb") as f:
                f.write(img1)
            print(f"Screenshot 1 salva com sucesso em: {path1}")

            # Ativar o toggle de juros e demonstrar cálculo bidirecional
            print("Ativando toggle de juros e cálculo bidirecional...")
            res_juros = await send_cmd(ws, 7, "Runtime.evaluate", {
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

                    const selParc = document.getElementById('global-cartao-parcelas');
                    if (selParc) selParc.value = '1';
                    calcularValoresAbaCartao();

                    return {
                        toggleChecked: toggle.checked,
                        valorLiquido: inpLiq ? inpLiq.value : null,
                        juros: inpJur ? inpJur.value : null,
                        totalFatura: document.getElementById('global-cartao-total-fatura')?.value,
                        previaParcelas: document.getElementById('global-cartao-previa-parcelas-aba')?.textContent
                    };
                })()
                """,
                "returnByValue": True
            })
            print("Dados pós cálculo de juros:", res_juros.get("result", {}).get("result", {}).get("value"))
            await asyncio.sleep(1)

            # Screenshot 2: Aba Cartao com Juros e Crédito Casado
            print("Tirando Screenshot 2: screenshot_modal_aba_cartao_juros.png...")
            shot2 = await send_cmd(ws, 8, "Page.captureScreenshot", {"format": "png"})
            img2 = base64.b64decode(shot2["result"]["data"])
            path2 = os.path.join(ARTIFACT_DIR, "screenshot_modal_aba_cartao_juros.png")
            with open(path2, "wb") as f:
                f.write(img2)
            print(f"Screenshot 2 salva com sucesso em: {path2}")

    finally:
        chrome_proc.terminate()
        try:
            chrome_proc.wait(timeout=3)
        except Exception:
            chrome_proc.kill()
        print("Finalizado!")

if __name__ == "__main__":
    asyncio.run(main())

