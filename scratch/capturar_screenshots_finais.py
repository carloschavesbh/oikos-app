import subprocess
import time
import os

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
artifact_dir = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"

# 1. Screenshot da fatura de Novembro/2026 (Coluna DATA COMPRA e tabela fluida)
out1 = os.path.join(artifact_dir, "screenshot_cartoes_data_compra_nov2026.png")
cmd1 = [
    chrome,
    "--headless=new",
    "--disable-gpu",
    "--window-size=1440,1050",
    f"--screenshot={out1}",
    "http://127.0.0.1:8000/cartoes?c=40&mes=11&ano=2026"
]
subprocess.run(cmd1, check=True)
print("Screenshot 1 salvo:", out1)

# 2. Screenshot com o Drawer Lateral de Edição aberto
out2 = os.path.join(artifact_dir, "screenshot_cartoes_drawer_edicao.png")
cmd2 = [
    chrome,
    "--headless=new",
    "--disable-gpu",
    "--window-size=1440,1050",
    "--virtual-time-budget=2000",
    f"--screenshot={out2}",
    "http://127.0.0.1:8000/cartoes?c=40&mes=11&ano=2026&demo_drawer=1"
]
subprocess.run(cmd2, check=True)
print("Screenshot 2 salvo:", out2)

# 3. Screenshot da fatura de Dezembro/2026 (Navegação de ciclo)
out3 = os.path.join(artifact_dir, "screenshot_cartoes_dez2026.png")
cmd3 = [
    chrome,
    "--headless=new",
    "--disable-gpu",
    "--window-size=1440,1050",
    f"--screenshot={out3}",
    "http://127.0.0.1:8000/cartoes?c=40&mes=12&ano=2026"
]
subprocess.run(cmd3, check=True)
print("Screenshot 3 salvo:", out3)

