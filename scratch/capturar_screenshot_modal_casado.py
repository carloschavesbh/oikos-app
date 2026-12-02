import subprocess
import os

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
artifact_dir = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"
out_modal = os.path.join(artifact_dir, "screenshot_modal_calculo_casado.png")

cmd = [
    chrome,
    "--headless=new",
    "--disable-gpu",
    "--window-size=1440,1050",
    "--virtual-time-budget=4000",
    f"--screenshot={out_modal}",
    "http://127.0.0.1:8000/cartoes?c=40&mes=11&ano=2026&demo_modal_casado=1"
]
subprocess.run(cmd, check=True)
print("Screenshot do modal salvo com sucesso:", out_modal)

