import subprocess, os

CHROME_PATH = r'C:\Program Files\Google\Chrome\Application\chrome.exe'
if not os.path.exists(CHROME_PATH):
    CHROME_PATH = r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'

out = r'C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba\screenshot_check_measure.png'
url = 'http://127.0.0.1:8000/lancamentos?mes=8&ano=2026'

subprocess.run([
    CHROME_PATH, '--headless=new', '--disable-gpu', '--window-size=1280,900',
    '--virtual-time-budget=2000', f'--screenshot={out}', url
], check=True)
print('Captura concluída:', os.path.getsize(out))

