import os
import sys
import time
import subprocess
import threading
import uvicorn

BASE_DIR = r"c:\Users\carlo\Downloads\Gerenciador financeiro"
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import web_app

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
if not os.path.exists(CHROME_PATH):
    CHROME_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

OUTPUT_DIR = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"
os.makedirs(OUTPUT_DIR, exist_ok=True)

SHOT_CARTOES_NOV = os.path.join(OUTPUT_DIR, "screenshot_cartoes_nov2026.png")
SHOT_CARTOES_DEZ = os.path.join(OUTPUT_DIR, "screenshot_cartoes_dez2026.png")
SHOT_LANC_DEZ = os.path.join(OUTPUT_DIR, "screenshot_lancamentos_dez2026.png")

PORT = 8098

def run_server():
    uvicorn.run(web_app.app, host="127.0.0.1", port=PORT, log_level="warning")

server_thread = threading.Thread(target=run_server, daemon=True)
server_thread.start()
time.sleep(2.5)

print(f"Servidor iniciado na porta {PORT}. Capturando screenshots...")

# 1. Cartões Nov/2026
subprocess.run([
    CHROME_PATH,
    "--headless=new",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1280,850",
    f"--screenshot={SHOT_CARTOES_NOV}",
    f"http://127.0.0.1:{PORT}/cartoes?mes=11&ano=2026"
], check=True)
print(f"[OK] Cartões Nov/2026 capturado: {SHOT_CARTOES_NOV}")

# 2. Cartões Dez/2026
subprocess.run([
    CHROME_PATH,
    "--headless=new",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1280,850",
    f"--screenshot={SHOT_CARTOES_DEZ}",
    f"http://127.0.0.1:{PORT}/cartoes?mes=12&ano=2026"
], check=True)
print(f"[OK] Cartões Dez/2026 capturado: {SHOT_CARTOES_DEZ}")

# 3. Lançamentos Dez/2026
subprocess.run([
    CHROME_PATH,
    "--headless=new",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1280,850",
    f"--screenshot={SHOT_LANC_DEZ}",
    f"http://127.0.0.1:{PORT}/lancamentos?mes=12&ano=2026"
], check=True)
print(f"[OK] Lançamentos Dez/2026 capturado: {SHOT_LANC_DEZ}")

print("Todas as capturas foram concluídas com sucesso!")

