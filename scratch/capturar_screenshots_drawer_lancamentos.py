import os
import subprocess
import time

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
ARTIFACT_DIR = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"

capturas = [
    {
        "url": "http://127.0.0.1:8000/lancamentos?mes=11&ano=2026&editar_id=2671",
        "output": os.path.join(ARTIFACT_DIR, "screenshot_gaveta_lancamento_aberta.png"),
        "size": "1366,860",
        "budget": "5000"
    },
    {
        "url": "http://127.0.0.1:8000/cartoes?mes=12&ano=2026",
        "output": os.path.join(ARTIFACT_DIR, "screenshot_cartao_dezembro_wellhub.png"),
        "size": "1366,860",
        "budget": "4000"
    },
    {
        "url": "http://127.0.0.1:8000/lancamentos?mes=11&ano=2026",
        "output": os.path.join(ARTIFACT_DIR, "screenshot_lancamentos_novembro_tabela.png"),
        "size": "1366,860",
        "budget": "4000"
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

