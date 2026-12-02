# -*- coding: utf-8 -*-
"""
Script de captura de telas Playwright para comprovação do split em Drive e Lançamentos.
"""
import asyncio
from playwright.async_api import async_playwright

async def capturar_telas():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={"width": 1280, "height": 800})
        page = await context.new_page()

        # 1. Tela Oikos Drive com Modal Novo Abastecimento e Split ativo
        print("Acessando /motorista...")
        await page.goto("http://localhost:8000/motorista", wait_until="networkidle")
        await page.wait_for_timeout(1000)

        # Clica para abrir modal de abastecimento
        btn_abast = page.locator("button:has-text('Novo Abastecimento')").first
        if await btn_abast.count() > 0:
            await btn_abast.click()
            await page.wait_for_timeout(500)

            # Ativa o toggle de split
            chk_split = page.locator("#abast-split-toggle")
            if await chk_split.count() > 0:
                await chk_split.check()
                await page.fill("#abast-valor-pago", "35.00")
                await page.fill("#abast-valor-pago-1", "25.00")
                await page.fill("#abast-valor-pago-2", "10.00")
                await page.wait_for_timeout(500)

            await page.screenshot(path="C:/Users/carlo/.gemini/antigravity/brain/895538f4-4f0c-45d1-addf-bc17659108ba/screenshot_drive_split_modal.png")
            print("Screenshot Drive Split salvo com sucesso!")

        # 2. Tela Lançamentos com Modal Global Aberto e Split ativo
        print("Acessando /lancamentos...")
        await page.goto("http://localhost:8000/lancamentos", wait_until="networkidle")
        await page.wait_for_timeout(1000)

        # Clica no botão flutuante '+'
        btn_fab = page.locator("#btn-fab-global")
        if await btn_fab.count() > 0:
            await btn_fab.click()
            await page.wait_for_timeout(400)
            btn_despesa = page.locator("#menu-dropdown-global button:has-text('Nova Despesa')")
            if await btn_despesa.count() > 0:
                await btn_despesa.click()
                await page.wait_for_timeout(600)

                # Ativa o toggle de split no modal global
                chk_split_global = page.locator("#global-check-split")
                if await chk_split_global.count() > 0:
                    await chk_split_global.check()
                    await page.fill("#global-input-valor", "100,00")
                    await page.fill("#global-input-descricao", "Supermercado Semanal")
                    await page.fill("#global-input-split-valor-1", "60,00")
                    await page.fill("#global-input-split-valor-2", "40,00")
                    await page.wait_for_timeout(500)

                await page.screenshot(path="C:/Users/carlo/.gemini/antigravity/brain/895538f4-4f0c-45d1-addf-bc17659108ba/screenshot_lancamentos_split_modal.png")
                print("Screenshot Lançamentos Split salvo com sucesso!")

        await browser.close()
        print("Todas as capturas foram concluídas!")

if __name__ == "__main__":
    asyncio.run(capturar_telas())

