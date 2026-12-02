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
OUTPUT_DIR = os.path.join(BASE_DIR, "scratch", "capturas_modal")

PORT = 8093
URL_BASE = f"http://127.0.0.1:{PORT}"

def run_server():
    uvicorn.run(web_app.app, host="127.0.0.1", port=PORT, log_level="warning")

server_thread = threading.Thread(target=run_server, daemon=True)
server_thread.start()
time.sleep(2.0)

# Criamos uma página temporária ou invocamos via query/JS
# Podemos abrir o dashboard e injetar JS pelo Chrome console ou via html estático local de teste
html_test = f"""<!DOCTYPE html>
<html>
<head><meta charset="utf-8"></head>
<body>
<iframe id="app-frame" src="{URL_BASE}/" style="width:100vw; height:100vh; border:none;"></iframe>
<script>
  window.onload = () => {{
    setTimeout(() => {{
      const win = document.getElementById('app-frame').contentWindow;
      if (win && win.abrirModalTransacaoGlobal) {{
        win.abrirModalTransacaoGlobal('recorrencia');
        setTimeout(() => {{
          win.alternarModoConsultaRecorrenciasGlobal();
        }}, 400);
      }}
    }}, 1000);
  }};
</script>
</body>
</html>
"""
temp_html_path = os.path.join(OUTPUT_DIR, "test_modal_global.html")
with open(temp_html_path, "w", encoding="utf-8") as f:
    f.write(html_test)

shot_recorr_global = os.path.join(OUTPUT_DIR, "screenshot_consulta_recorrencias_global.png")
cmd = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1280,850",
    f"--screenshot={shot_recorr_global}",
    temp_html_path
]
subprocess.run(cmd, check=True)
shutil.copy2(shot_recorr_global, os.path.join(ARTIFACT_DIR, "screenshot_consulta_recorrencias_global.png"))
print(f"Screenshot consulta recorrencias salva em artefatos: {os.path.getsize(shot_recorr_global)} bytes")

