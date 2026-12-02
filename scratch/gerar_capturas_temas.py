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

OUTPUT_DIR = os.path.join(BASE_DIR, "scratch", "capturas_visao_geral_corrigida")
os.makedirs(OUTPUT_DIR, exist_ok=True)

SHOT_DARK_DESKTOP = os.path.join(OUTPUT_DIR, "screenshot_visao_geral_dark_desktop.png")
SHOT_LIGHT_DESKTOP = os.path.join(OUTPUT_DIR, "screenshot_visao_geral_light_desktop.png")
SHOT_DARK_MOBILE = os.path.join(OUTPUT_DIR, "screenshot_visao_geral_dark_mobile.png")
SHOT_LIGHT_MOBILE = os.path.join(OUTPUT_DIR, "screenshot_visao_geral_light_mobile.png")

PORT = 8092
URL_BASE = f"http://127.0.0.1:{PORT}"

def run_server():
    uvicorn.run(web_app.app, host="127.0.0.1", port=PORT, log_level="warning")

server_thread = threading.Thread(target=run_server, daemon=True)
server_thread.start()
time.sleep(2.5)

print(f"Servidor iniciado em {URL_BASE}")

# 1. Captura Desktop Dark (1440x950)
cmd_dark_desktop = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1440,950",
    f"--screenshot={SHOT_DARK_DESKTOP}",
    f"{URL_BASE}/?theme=dark"
]
print("Capturando Desktop Dark real...")
subprocess.run(cmd_dark_desktop, check=True)
print(f"Desktop Dark salvo: {os.path.getsize(SHOT_DARK_DESKTOP)} bytes")

# 2. Captura Desktop Light (1440x950)
cmd_light_desktop = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1440,950",
    f"--screenshot={SHOT_LIGHT_DESKTOP}",
    f"{URL_BASE}/?theme=light"
]
print("Capturando Desktop Light real...")
subprocess.run(cmd_light_desktop, check=True)
print(f"Desktop Light salvo: {os.path.getsize(SHOT_LIGHT_DESKTOP)} bytes")

# 3. Captura Mobile Dark (390x844)
cmd_dark_mobile = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=390,844",
    f"--screenshot={SHOT_DARK_MOBILE}",
    f"{URL_BASE}/?theme=dark"
]
print("Capturando Mobile Dark real...")
subprocess.run(cmd_dark_mobile, check=True)
print(f"Mobile Dark salvo: {os.path.getsize(SHOT_DARK_MOBILE)} bytes")

# 4. Captura Mobile Light (390x844)
cmd_light_mobile = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=390,844",
    f"--screenshot={SHOT_LIGHT_MOBILE}",
    f"{URL_BASE}/?theme=light"
]
print("Capturando Mobile Light real...")
subprocess.run(cmd_light_mobile, check=True)
print(f"Mobile Light salvo: {os.path.getsize(SHOT_LIGHT_MOBILE)} bytes")

# Copiar para diretório de artefatos
ARTIFACT_DIR = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"
for src_f, name in [
    (SHOT_DARK_DESKTOP, "screenshot_visao_geral_dark_desktop.png"),
    (SHOT_LIGHT_DESKTOP, "screenshot_visao_geral_light_desktop.png"),
    (SHOT_DARK_MOBILE, "screenshot_visao_geral_dark_mobile.png"),
    (SHOT_LIGHT_MOBILE, "screenshot_visao_geral_light_mobile.png"),
]:
    dst = os.path.join(ARTIFACT_DIR, name)
    shutil.copy2(src_f, dst)
    print(f"Artefato gerado: {dst}")

print("Todas as 4 capturas foram geradas e salvas com sucesso!")

