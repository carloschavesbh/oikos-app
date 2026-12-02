import subprocess
import os

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
OUTPUT = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba\screenshot_teste_editar_despesa_71.png"
URL = "http://127.0.0.1:8000/lancamentos?editar_id=71"

args = [
    CHROME_PATH,
    "--headless=new",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1280,950",
    "--virtual-time-budget=3000",
    f"--screenshot={OUTPUT}",
    URL
]

print("Executando Chrome headless para abrir lancamentos?editar_id=71...")
subprocess.run(args, check=True)
if os.path.exists(OUTPUT):
    print("Screenshot salvo:", OUTPUT, "tamanho:", os.path.getsize(OUTPUT))
else:
    print("Screenshot nao gerado")

