# -*- coding: utf-8 -*-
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

SHOT_DRIVE_SPLIT = os.path.join(OUTPUT_DIR, "screenshot_drive_split.png")
SHOT_LANCAMENTOS_SPLIT = os.path.join(OUTPUT_DIR, "screenshot_lancamentos_split.png")

PORT = 8097

def run_server():
    uvicorn.run(web_app.app, host="127.0.0.1", port=PORT, log_level="warning")

server_thread = threading.Thread(target=run_server, daemon=True)
server_thread.start()
time.sleep(2.5)

print(f"Servidor iniciado na porta {PORT}. Capturando screenshots...")

# 1. Drive
subprocess.run([
    CHROME_PATH,
    "--headless=new",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1280,850",
    f"--screenshot={SHOT_DRIVE_SPLIT}",
    f"http://127.0.0.1:{PORT}/drive"
], check=True)
print(f"[OK] Drive capturado: {SHOT_DRIVE_SPLIT}")

# 2. Lançamentos
subprocess.run([
    CHROME_PATH,
    "--headless=new",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1280,850",
    f"--screenshot={SHOT_LANCAMENTOS_SPLIT}",
    f"http://127.0.0.1:{PORT}/lancamentos"
], check=True)
print(f"[OK] Lançamentos capturado: {SHOT_LANCAMENTOS_SPLIT}")

print("Concluído com sucesso!")

