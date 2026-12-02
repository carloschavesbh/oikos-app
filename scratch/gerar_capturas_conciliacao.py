import os
import sys
import time
import subprocess
import threading
import uvicorn
import shutil

BASE_DIR = r"c:\Users\carlo\Downloads\Gerenciador financeiro"
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

import web_app

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
if not os.path.exists(CHROME_PATH):
    CHROME_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

ARTIFACT_DIR = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"
SHOT_DESKTOP_DARK = os.path.join(ARTIFACT_DIR, "screenshot_conciliacao_dark_desktop.png")
SHOT_DESKTOP_LIGHT = os.path.join(ARTIFACT_DIR, "screenshot_conciliacao_light_desktop.png")
SHOT_MOBILE_DARK = os.path.join(ARTIFACT_DIR, "screenshot_conciliacao_dark_mobile.png")
SHOT_MOBILE_LIGHT = os.path.join(ARTIFACT_DIR, "screenshot_conciliacao_light_mobile.png")

PORT = 8094
URL_BASE = f"http://127.0.0.1:{PORT}"

def run_server():
    uvicorn.run(web_app.app, host="127.0.0.1", port=PORT, log_level="warning")

server_thread = threading.Thread(target=run_server, daemon=True)
server_thread.start()
time.sleep(2.5)

print(f"Servidor iniciado em {URL_BASE}")

# 1. Desktop Dark (1440x950)
cmd_desktop_dark = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1440,950",
    f"--screenshot={SHOT_DESKTOP_DARK}",
    f"{URL_BASE}/conciliacao?theme=dark"
]
print("Capturando Conciliação Desktop Dark...")
subprocess.run(cmd_desktop_dark, check=True)

# 2. Desktop Light (1440x950)
cmd_desktop_light = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1440,950",
    f"--screenshot={SHOT_DESKTOP_LIGHT}",
    f"{URL_BASE}/conciliacao?theme=light"
]
print("Capturando Conciliação Desktop Light...")
subprocess.run(cmd_desktop_light, check=True)

# 3. Mobile Dark (390x844)
cmd_mobile_dark = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=390,844",
    f"--screenshot={SHOT_MOBILE_DARK}",
    f"{URL_BASE}/conciliacao?theme=dark"
]
print("Capturando Conciliação Mobile Dark...")
subprocess.run(cmd_mobile_dark, check=True)

# 4. Mobile Light (390x844)
cmd_mobile_light = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=390,844",
    f"--screenshot={SHOT_MOBILE_LIGHT}",
    f"{URL_BASE}/conciliacao?theme=light"
]
print("Capturando Conciliação Mobile Light...")
subprocess.run(cmd_mobile_light, check=True)

print("Todas as capturas geradas com sucesso!")

