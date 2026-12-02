import os
import sys
import time
import subprocess
import shutil

ARTIFACT_DIR = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"
SHOT_DESKTOP_DARK = os.path.join(ARTIFACT_DIR, "screenshot_lancamentos_dark_desktop.png")
SHOT_DESKTOP_LIGHT = os.path.join(ARTIFACT_DIR, "screenshot_lancamentos_light_desktop.png")
SHOT_MOBILE_DARK = os.path.join(ARTIFACT_DIR, "screenshot_lancamentos_dark_mobile.png")
SHOT_MOBILE_LIGHT = os.path.join(ARTIFACT_DIR, "screenshot_lancamentos_light_mobile.png")

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
if not os.path.exists(CHROME_PATH):
    CHROME_PATH = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

URL_BASE = "http://127.0.0.1:8000/lancamentos?mes=11&ano=2026"

# 1. Desktop Dark (1440x950)
cmd_desktop_dark = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1440,950",
    f"--screenshot={SHOT_DESKTOP_DARK}",
    f"{URL_BASE}&theme=dark"
]
print("Capturando Lançamentos Desktop Dark...")
subprocess.run(cmd_desktop_dark, check=True)

# 2. Desktop Light (1440x950)
cmd_desktop_light = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=1440,950",
    f"--screenshot={SHOT_DESKTOP_LIGHT}",
    f"{URL_BASE}&theme=light"
]
print("Capturando Lançamentos Desktop Light...")
subprocess.run(cmd_desktop_light, check=True)

# 3. Mobile Dark (390x844)
cmd_mobile_dark = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=390,844",
    f"--screenshot={SHOT_MOBILE_DARK}",
    f"{URL_BASE}&theme=dark"
]
print("Capturando Lançamentos Mobile Dark...")
subprocess.run(cmd_mobile_dark, check=True)

# 4. Mobile Light (390x844)
cmd_mobile_light = [
    CHROME_PATH,
    "--headless",
    "--disable-gpu",
    "--hide-scrollbars",
    "--window-size=390,844",
    f"--screenshot={SHOT_MOBILE_LIGHT}",
    f"{URL_BASE}&theme=light"
]
print("Capturando Lançamentos Mobile Light...")
subprocess.run(cmd_mobile_light, check=True)

print("Todas as capturas foram geradas com sucesso!")

