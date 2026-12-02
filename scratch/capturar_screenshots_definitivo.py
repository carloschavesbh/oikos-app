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
    profile_dir = os.path.join(os.environ.get("TEMP", "C:\\Temp"), "chrome_cdp_profile_def")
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
        res = urllib.request.urlopen("http://127.0.0.1:9222/json")
        tabs = json.loads(res.read().decode())
        ws_url = tabs[0]["webSocketDebuggerUrl"]

        async with websockets.connect(ws_url, max_size=50*1024*1024) as ws:
            await send_cmd(ws, 1, "Page.enable")
            await send_cmd(ws, 2, "Emulation.setDeviceMetricsOverride", {
                "width": 1366,
                "height": 950,
                "deviceScaleFactor": 1,
                "mobile": False
            })

            print("Navegando para http://127.0.0.1:8000/lancamentos...")
            await send_cmd(ws, 3, "Page.navigate", {"url": "http://127.0.0.1:8000/lancamentos"})

            # Aguardar parsing completo do HTML e funções globais
            for i in range(40):
                res_check = await send_cmd(ws, 10 + i, "Runtime.evaluate", {
                    "expression": """
                    ({
                        pronto: (typeof abrirModalTransacaoGlobal === 'function') && !!document.getElementById('modal-transacao-global')
                    })
                    """,
                    "returnByValue": True
                })
                val = res_check.get("result", {}).get("result", {}).get("value")
                if val and val.get("pronto"):
                    print(f"Página pronta após {i*0.3:.1f}s!")
                    break
                await asyncio.sleep(0.3)

            # 1. Abrir Modal na Aba Especialista "Cartão"
            print("Abrindo modal na aba cartao...")
            res_open = await send_cmd(ws, 100, "Runtime.evaluate", {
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
                        modalHidden: document.getElementById('modal-transacao-global').classList.contains('hidden'),
                        painelCartaoHidden: document.getElementById('painel-modal-cartao').classList.contains('hidden'),
                        tituloModal: document.getElementById('global-modal-titulo').textContent
                    };
                })()
                """,
                "awaitPromise": True,
                "returnByValue": True
            })
            print("Status abertura modal Cartão:", res_open.get("result", {}).get("result", {}).get("value"))
            await asyncio.sleep(1)

            # Captura Screenshot 1: Aba Especialista Cartão (Layout Padrão à vista/parcelado)
            print("Capturando screenshot 1: screenshot_modal_aba_cartao.png...")
            shot1 = await send_cmd(ws, 101, "Page.captureScreenshot", {"format": "png"})
            img1 = base64.b64decode(shot1["result"]["data"])
            path1 = os.path.join(ARTIFACT_DIR, "screenshot_modal_aba_cartao.png")
            with open(path1, "wb") as f:
                f.write(img1)
            print(f"Screenshot 1 salva com sucesso em: {path1}")

            # 2. Ativar Toggle de Juros / Empréstimo e demonstrar cálculo bidirecional
            print("Configurando operação de empréstimo com juros e crédito casado...")
            res_juros = await send_cmd(ws, 102, "Runtime.evaluate", {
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
                        previaParcelas: document.getElementById('global-cartao-previa-parcelas-aba')?.textContent,
                        creditoMarcado: document.getElementById('global-cartao-creditar-receita')?.checked,
                        contaDestinoSelecionada: document.getElementById('global-cartao-conta-destino')?.selectedOptions[0]?.text
                    };
                })()
                """,
                "returnByValue": True
            })
            print("Dados pós cálculo de juros:", res_juros.get("result", {}).get("result", {}).get("value"))
            await asyncio.sleep(1)

            # Captura Screenshot 2: Aba Cartão com Juros e Crédito Casado em Conta
            print("Capturando screenshot 2: screenshot_modal_aba_cartao_juros.png...")
            shot2 = await send_cmd(ws, 103, "Page.captureScreenshot", {"format": "png"})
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
        print("Chrome finalizado!")

if __name__ == "__main__":
    asyncio.run(main())

