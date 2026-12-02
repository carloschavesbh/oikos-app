import os
import subprocess
import time

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
ARTIFACT_DIR = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"

capturas = [
    {
        "url": "http://127.0.0.1:8000/cartoes",
        "output": os.path.join(ARTIFACT_DIR, "screenshot_cartoes_wellhub_fixo.png"),
        "size": "1366,860",
        "budget": "4000"
    },
    {
        "url": "http://127.0.0.1:8000/cartoes?demo_editar_cartao=1",
        "output": os.path.join(ARTIFACT_DIR, "screenshot_cartoes_edicao_cor.png"),
        "size": "1366,860",
        "budget": "4500"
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

print("Todas as capturas concluidas com sucesso!")

