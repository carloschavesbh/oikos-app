import os
import subprocess
import time

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
ARTIFACT_DIR = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"

capturas = [
    {
        "url": "http://127.0.0.1:8000/lancamentos?modal_aba=cartao",
        "output": os.path.join(ARTIFACT_DIR, "screenshot_modal_aba_cartao.png"),
        "size": "1366,860",
        "budget": "5000"
    },
    {
        "url": "http://127.0.0.1:8000/lancamentos?modal_aba=cartao&simular_juros=1",
        "output": os.path.join(ARTIFACT_DIR, "screenshot_modal_aba_cartao_juros.png"),
        "size": "1366,950",
        "budget": "5000"
    }
]

for cap in capturas:
    args = [
        CHROME_PATH,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        f"--window-size={cap['size']}",
        f"--virtual-time-budget={cap['budget']}",
        f"--screenshot={cap['output']}",
        cap['url']
    ]
    print(f"Capturando: {cap['output']}...")
    subprocess.run(args, check=True)
    print(f"Salvo: {cap['output']}")

print("Capturas da aba Cartao concluidas com sucesso!")

