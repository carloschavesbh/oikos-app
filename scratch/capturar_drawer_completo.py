import subprocess
import time
import os

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
artifact_dir = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"
out2 = os.path.join(artifact_dir, "screenshot_cartoes_drawer_edicao.png")

# Rodar headless com tempo suficiente para transição de 300ms terminar
cmd2 = [
    chrome,
    "--headless=new",
    "--disable-gpu",
    "--window-size=1440,1050",
    "--virtual-time-budget=5000",
    f"--screenshot={out2}",
    "http://127.0.0.1:8000/cartoes?c=40&mes=11&ano=2026&demo_drawer=1"
]
subprocess.run(cmd2, check=True)
print("Screenshot 2 atualizado:", out2)

