import os
import subprocess
import time

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUTPUT = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba\screenshot_assistente_oikos_chat.png"
URL = "http://127.0.0.1:8000/lancamentos?demo_chat=qual%20meu%20saldo"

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

print("Executando Chrome headless para capturar chat...")
subprocess.run(args, check=True)
print(f"Screenshot salvo em {OUTPUT}, tamanho: {os.path.getsize(OUTPUT)} bytes")

