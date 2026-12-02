import subprocess
import os

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
artifact_dir = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"

# 1. Desktop Screenshot dos 4 cards de Lançamentos
out_desktop = os.path.join(artifact_dir, "screenshot_lancamentos_4cards_saldo.png")
cmd1 = [
    chrome,
    "--headless=new",
    "--disable-gpu",
    "--window-size=1500,950",
    "--virtual-time-budget=3000",
    f"--screenshot={out_desktop}",
    "http://127.0.0.1:8000/lancamentos"
]
print("Capturando screenshot desktop de /lancamentos...")
subprocess.run(cmd1, check=True)
print("Screenshot desktop gerado:", os.path.exists(out_desktop), os.path.getsize(out_desktop))

# 2. Responsivo / Mobile Screenshot
out_mobile = os.path.join(artifact_dir, "screenshot_lancamentos_cards_mobile.png")
cmd2 = [
    chrome,
    "--headless=new",
    "--disable-gpu",
    "--window-size=430,932",
    "--virtual-time-budget=3000",
    f"--screenshot={out_mobile}",
    "http://127.0.0.1:8000/lancamentos"
]
print("Capturando screenshot mobile de /lancamentos...")
subprocess.run(cmd2, check=True)
print("Screenshot mobile gerado:", os.path.exists(out_mobile), os.path.getsize(out_mobile))

print("Todas as capturas finalizadas com sucesso!")

