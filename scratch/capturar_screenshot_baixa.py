import os
import subprocess
import time

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUTPUT = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba\screenshot_modal_baixa_juros_desconto.png"
URL = "http://127.0.0.1:8000/lancamentos?demo_baixa=1"

args = [
    CHROME_PATH,
    "--headless=new",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1280,950",
    "--virtual-time-budget=4500",
    f"--screenshot={OUTPUT}",
    URL
]

print("Executando Chrome headless para captura do modal de baixa...")
subprocess.run(args, check=True)
if os.path.exists(OUTPUT):
    print(f"Screenshot salvo em {OUTPUT}, tamanho: {os.path.getsize(OUTPUT)} bytes")
else:
    print("Erro: screenshot não encontrado")

