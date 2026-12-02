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

OUTPUT_DIR = os.path.join(BASE_DIR, "scratch", "capturas_visao_geral")
os.makedirs(OUTPUT_DIR, exist_ok=True)

SHOT_DESKTOP = os.path.join(OUTPUT_DIR, "screenshot_visao_geral_desktop.png")
SHOT_MOBILE = os.path.join(OUTPUT_DIR, "screenshot_visao_geral_mobile.png")

# Configurar porta 8089
PORT = 8089
URL_BASE = f"http://127.0.0.1:{PORT}"

def run_server():
    uvicorn.run(web_app.app, host="127.0.0.1", port=PORT, log_level="warning")

server_thread = threading.Thread(target=run_server, daemon=True)
server_thread.start()
time.sleep(2)

print(f"Servidor iniciado em {URL_BASE}")

# 1. Captura Desktop (1440x950)
cmd_desktop = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1440,950",
    f"--screenshot={SHOT_DESKTOP}",
    URL_BASE + "/"
]
print("Capturando Desktop real...")
subprocess.run(cmd_desktop, check=True)
print(f"Captura desktop salva em: {SHOT_DESKTOP} ({os.path.getsize(SHOT_DESKTOP)} bytes)")

# 2. Captura Mobile (390x844)
cmd_mobile = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=390,844",
    f"--screenshot={SHOT_MOBILE}",
    URL_BASE + "/"
]
print("Capturando Mobile real...")
subprocess.run(cmd_mobile, check=True)
print(f"Captura mobile salva em: {SHOT_MOBILE} ({os.path.getsize(SHOT_MOBILE)} bytes)")

# Copiar para pasta de artefatos
ARTIFACT_DIR = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"
dst_desktop = os.path.join(ARTIFACT_DIR, "screenshot_visao_geral_desktop.png")
dst_mobile = os.path.join(ARTIFACT_DIR, "screenshot_visao_geral_mobile.png")

import shutil
shutil.copy2(SHOT_DESKTOP, dst_desktop)
shutil.copy2(SHOT_MOBILE, dst_mobile)
print(f"Capturas copiadas para diretório de artefatos: {dst_desktop} e {dst_mobile}")

print("Concluído!")

