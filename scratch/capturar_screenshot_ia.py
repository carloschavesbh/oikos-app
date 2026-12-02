import sys
import time
from playwright.sync_api import sync_playwright

def main():
    target_path = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba\screenshot_ia_lancamento_rapido.png"
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(viewport={"width": 1280, "height": 900})
        page = context.new_page()
        
        print("Navegando para /lancamentos...")
        page.goto("http://127.0.0.1:8000/lancamentos", wait_until="networkidle")
        time.sleep(1)

        # Clica no botão flutuante '+'
        print("Abrindo modal global...")
        page.evaluate("abrirModalTransacaoGlobal('despesa')")
        time.sleep(1)

        # Preenche o input da IA
        print("Digitando frase no campo de IA...")
        page.fill("#ia-input-texto", "Paguei 89 de luz hoje no Mercado Pago")
        time.sleep(0.5)

        # Clica em Interpretar
        print("Clicando em Interpretar...")
        page.click("#btn-interpretar-ia")

        # Aguarda preenchimento
        page.wait_for_function("document.getElementById('global-input-valor').value === '89,00'", timeout=5000)
        time.sleep(1)

        print("Capturando screenshot...")
        page.screenshot(path=target_path, full_page=False)
        print(f"Screenshot salvo em {target_path}")

        browser.close()

if __name__ == "__main__":
    main()

