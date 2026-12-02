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

SHOT_DRIVE_DESKTOP = os.path.join(OUTPUT_DIR, "screenshot_drive_abastecimentos_desktop.png")
SHOT_DRIVE_MOBILE = os.path.join(OUTPUT_DIR, "screenshot_drive_abastecimentos_mobile.png")

PORT = 8099

def run_server():
    uvicorn.run(web_app.app, host="127.0.0.1", port=PORT, log_level="warning")

server_thread = threading.Thread(target=run_server, daemon=True)
server_thread.start()
time.sleep(2.5)

print(f"Servidor iniciado na porta {PORT}. Capturando screenshots...")

# 1. Desktop 1280x850
subprocess.run([
    CHROME_PATH,
    "--headless=new",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1280,850",
    f"--screenshot={SHOT_DRIVE_DESKTOP}",
    f"http://127.0.0.1:{PORT}/drive"
], check=True)
print(f"[OK] Desktop capturado: {SHOT_DRIVE_DESKTOP}")

# 2. Mobile 390x844
subprocess.run([
    CHROME_PATH,
    "--headless=new",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=390,844",
    f"--screenshot={SHOT_DRIVE_MOBILE}",
    f"http://127.0.0.1:{PORT}/drive"
], check=True)
print(f"[OK] Mobile capturado: {SHOT_DRIVE_MOBILE}")

print("Screenshots capturados com sucesso!")

