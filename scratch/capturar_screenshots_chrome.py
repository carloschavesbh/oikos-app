import os, subprocess, time

CHROME_PATH = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
ARTIFACTS_DIR = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"

capturas = [
    (
        "http://127.0.0.1:8000/cartoes?mes=11&ano=2026",
        os.path.join(ARTIFACTS_DIR, "screenshot_fatura_paga_nov2026.png")
    ),
    (
        "http://127.0.0.1:8000/cartoes?demo_modal_juros=1&mes=11&ano=2026",
        os.path.join(ARTIFACTS_DIR, "screenshot_modal_mascara_subcategoria.png")
    ),
    (
        "http://127.0.0.1:8000/cartoes?demo_drawer=1&mes=11&ano=2026",
        os.path.join(ARTIFACTS_DIR, "screenshot_drawer_subcategoria_cerbasi.png")
    )
]

for url, output in capturas:
    args = [
        CHROME_PATH,
        "--headless=new",
        "--disable-gpu",
        "--hide-scrollbars",
        "--window-size=1280,950",
        "--virtual-time-budget=4000",
        f"--screenshot={output}",
        url
    ]
    print(f"Capturando {url}...")
    subprocess.run(args, check=True)
    print(f"Salvo em {output}, tamanho: {os.path.getsize(output)} bytes")

