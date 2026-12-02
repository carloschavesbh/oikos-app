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

OUTPUT_DIR = os.path.join(BASE_DIR, "scratch", "capturas_modal")
os.makedirs(OUTPUT_DIR, exist_ok=True)
ARTIFACT_DIR = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"

PORT = 8092
URL_BASE = f"http://127.0.0.1:{PORT}"

def run_server():
    uvicorn.run(web_app.app, host="127.0.0.1", port=PORT, log_level="warning")

server_thread = threading.Thread(target=run_server, daemon=True)
server_thread.start()
time.sleep(2.5)

print(f"Servidor iniciado em {URL_BASE}")

# Localiza um ID de transação recorrente para abrir na tela de lançamentos (ex: Claro ou Copasa)
import sqlite3
conn = sqlite3.connect("financas_remodelacao.db")
c = conn.cursor()
c.execute("SELECT id FROM transacoes WHERE grupo_parcelamento = 'fixa_claro_carlos' AND data >= '2026-11-01' LIMIT 1")
r = c.fetchone()
recorr_id = r[0] if r else 71
conn.close()

# 1. Desktop Normal (1440x900) - Modal Edição de Recorrência
shot_desktop = os.path.join(OUTPUT_DIR, "screenshot_modal_lancamento_desktop.png")
cmd_desktop = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1440,900",
    f"--screenshot={shot_desktop}",
    f"{URL_BASE}/lancamentos?periodo=2026-11&modal_id={recorr_id}"
]
print("Capturando Desktop Normal (1440x900)...")
subprocess.run(cmd_desktop, check=True)
shutil.copy2(shot_desktop, os.path.join(ARTIFACT_DIR, "screenshot_modal_lancamento_desktop.png"))

# 2. Desktop Zoom 125% / Janela Baixa (1152x680)
shot_zoom125 = os.path.join(OUTPUT_DIR, "screenshot_modal_lancamento_zoom125.png")
cmd_zoom125 = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1152,680",
    f"--screenshot={shot_zoom125}",
    f"{URL_BASE}/lancamentos?periodo=2026-11&modal_id={recorr_id}"
]
print("Capturando Desktop Zoom 125% (1152x680)...")
subprocess.run(cmd_zoom125, check=True)
shutil.copy2(shot_zoom125, os.path.join(ARTIFACT_DIR, "screenshot_modal_lancamento_zoom125.png"))

# 3. Desktop Zoom 150% / Janela Muito Baixa (960x520)
shot_zoom150 = os.path.join(OUTPUT_DIR, "screenshot_modal_lancamento_zoom150.png")
cmd_zoom150 = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=960,520",
    f"--screenshot={shot_zoom150}",
    f"{URL_BASE}/lancamentos?periodo=2026-11&modal_id={recorr_id}"
]
print("Capturando Desktop Zoom 150% (960x520)...")
subprocess.run(cmd_zoom150, check=True)
shutil.copy2(shot_zoom150, os.path.join(ARTIFACT_DIR, "screenshot_modal_lancamento_zoom150.png"))

# 4. Mobile (390x844)
shot_mobile = os.path.join(OUTPUT_DIR, "screenshot_modal_lancamento_mobile.png")
cmd_mobile = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=390,844",
    f"--screenshot={shot_mobile}",
    f"{URL_BASE}/lancamentos?periodo=2026-11&modal_id={recorr_id}"
]
print("Capturando Mobile (390x844)...")
subprocess.run(cmd_mobile, check=True)
shutil.copy2(shot_mobile, os.path.join(ARTIFACT_DIR, "screenshot_modal_lancamento_mobile.png"))

print("Todas as capturas geradas e copiadas com sucesso!")

