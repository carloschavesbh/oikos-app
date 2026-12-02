import subprocess
import os

chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
artifact_dir = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"

# 1. Screenshot do modal Confirmar Pagamento de Fatura
out_modal = os.path.join(artifact_dir, "screenshot_modal_pagar_fatura.png")
cmd1 = [
    chrome,
    "--headless=new",
    "--disable-gpu",
    "--window-size=1440,1050",
    "--virtual-time-budget=4000",
    f"--screenshot={out_modal}",
    "http://127.0.0.1:8000/cartoes?c=40&mes=11&ano=2026&demo_modal_pagar_fatura=1"
]
print("Capturando modal de pagamento de fatura...")
subprocess.run(cmd1, check=True)
print("1/3 Screenshot modal:", os.path.exists(out_modal), os.path.getsize(out_modal))

# 2. Screenshot da tela de cartões com a fatura paga
out_cartoes = os.path.join(artifact_dir, "screenshot_cartoes_fatura_paga.png")
cmd2 = [
    chrome,
    "--headless=new",
    "--disable-gpu",
    "--window-size=1440,1050",
    "--virtual-time-budget=4000",
    f"--screenshot={out_cartoes}",
    "http://127.0.0.1:8000/cartoes?c=40&mes=11&ano=2026"
]
print("Capturando tela de cartões com fatura paga...")
subprocess.run(cmd2, check=True)
print("2/3 Screenshot cartões:", os.path.exists(out_cartoes), os.path.getsize(out_cartoes))

# 3. Screenshot da visão geral com os saldos atualizados
out_visao = os.path.join(artifact_dir, "screenshot_visao_geral_saldo_debitado.png")
cmd3 = [
    chrome,
    "--headless=new",
    "--disable-gpu",
    "--window-size=1440,1050",
    "--virtual-time-budget=4000",
    f"--screenshot={out_visao}",
    "http://127.0.0.1:8000/"
]
print("Capturando tela de visão geral...")
subprocess.run(cmd3, check=True)
print("3/3 Screenshot visão geral:", os.path.exists(out_visao), os.path.getsize(out_visao))

print("\nTodas as capturas geradas com sucesso!")

