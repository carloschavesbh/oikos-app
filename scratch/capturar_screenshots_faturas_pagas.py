import asyncio, sys, os
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page(viewport={"width": 1280, "height": 900})
        
        # 1. Screenshot da Fatura Paga de Novembro/2026
        await page.goto("http://localhost:8000/cartoes?mes=11&ano=2026", wait_until="networkidle")
        await page.screenshot(path=r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba\screenshot_fatura_paga_nov2026.png")
        print("Screenshot 1 captured: fatura paga nov2026")
        
        # 2. Screenshot do Modal Nova Despesa com máscara e subcategoria Cerbasi
        await page.goto("http://localhost:8000/cartoes?demo_modal_juros=1&mes=11&ano=2026", wait_until="networkidle")
        await page.wait_for_timeout(700)
        await page.screenshot(path=r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba\screenshot_modal_mascara_subcategoria.png")
        print("Screenshot 2 captured: modal mascara subcategoria")

        # 3. Screenshot do Drawer de Edição com subcategoria e máscara
        await page.goto("http://localhost:8000/cartoes?demo_drawer=1&mes=11&ano=2026", wait_until="networkidle")
        await page.wait_for_timeout(700)
        await page.screenshot(path=r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba\screenshot_drawer_subcategoria_cerbasi.png")
        print("Screenshot 3 captured: drawer subcategoria cerbasi")
        
        await browser.close()

if __name__ == "__main__":
    asyncio.run(run())

