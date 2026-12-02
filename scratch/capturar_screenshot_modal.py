import asyncio
import os
from playwright.async_api import async_playwright

async def run():
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(viewport={'width': 1280, 'height': 800})
        page = await context.new_page()

        # Acessa a tela de lançamentos
        await page.goto('http://127.0.0.1:8000/lancamentos', wait_until='networkidle')

        # Abre o modal de baixa global programaticamente com os dados solicitados pelo teste
        # Valor Original: 26,54
        await page.evaluate("""() => {
            abrirModalBaixaGlobal({
                id: 2629,
                desc: 'Angelical Decor - Parcela Paga Leve',
                valorOriginal: 26.54,
                contaNome: 'Mercado Pago',
                titulo: 'Registrar Pagamento'
            });
        }""")

        await page.wait_for_selector('#modal-baixa-pagamento-global:not(.hidden)', timeout=3000)

        # Preenche Juros com 2,50
        juros_input = page.locator('#modal-baixa-juros')
        await juros_input.fill('2,50')
        await juros_input.dispatch_event('input')

        # Aguarda recálculo dinâmico
        await page.wait_for_timeout(500)

        # Verifica se o total atualizou para R$ 29,04
        total_fmt = await page.locator('#modal-baixa-valor-total-fmt').text_content()
        print('Total calculado no modal:', total_fmt)

        # Tira screenshot do modal aberto
        artifact_path = r'C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba\screenshot_modal_baixa_juros_desconto.png'
        await page.screenshot(path=artifact_path, full_page=False)
        print('Screenshot salva em:', artifact_path)

        await browser.close()

if __name__ == '__main__':
    asyncio.run(run())

