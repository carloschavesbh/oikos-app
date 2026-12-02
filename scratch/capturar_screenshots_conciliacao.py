import subprocess
import os

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
artifact_dir = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"

# 1. Screenshot geral da conciliação com a prévia de novembro (28 movimentações)
out_geral = os.path.join(artifact_dir, "screenshot_conciliacao_novembro_previa.png")
cmd1 = [
    chrome,
    "--headless=new",
    "--disable-gpu",
    "--window-size=1500,1100",
    "--virtual-time-budget=4000",
    f"--screenshot={out_geral}",
    "http://127.0.0.1:8000/conciliacao?demo_novembro=1"
]
print("Capturando prévia de conciliação novembro...")
subprocess.run(cmd1, check=True)
print("1/2 Screenshot prévia geral:", os.path.exists(out_geral), os.path.getsize(out_geral))

# 2. Screenshot detalhado da linha 8 (Supermercados BH com card ID 2674)
out_linha8 = os.path.join(artifact_dir, "screenshot_conciliacao_linha8_supermercado_detalhe.png")
cmd2 = [
    chrome,
    "--headless=new",
    "--disable-gpu",
    "--window-size=1500,900",
    "--virtual-time-budget=4000",
    f"--screenshot={out_linha8}",
    "http://127.0.0.1:8000/conciliacao?demo_novembro=1"
]
print("Capturando detalhe da linha 8...")
subprocess.run(cmd2, check=True)
print("2/2 Screenshot detalhe linha 8:", os.path.exists(out_linha8), os.path.getsize(out_linha8))

print("Capturas concluídas!")

