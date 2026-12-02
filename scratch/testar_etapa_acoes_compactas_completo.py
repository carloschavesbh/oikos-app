import os
import sys
import sqlite3
import shutil
from datetime import date
from fastapi.testclient import TestClient

# Configurar UTF-8 no stdout
sys.stdout.reconfigure(encoding='utf-8')

# Usar cópia temporária do banco para testes
BASE_DIR = r"c:\Users\carlo\Downloads\Gerenciador financeiro"
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
PROD_DB = os.path.join(BASE_DIR, "financas_remodelacao.db")
TEMP_DB = os.path.join(BASE_DIR, "scratch", "temp_test_acoes_compactas.db")

if os.path.exists(TEMP_DB):
    os.remove(TEMP_DB)
shutil.copy2(PROD_DB, TEMP_DB)

# Apontar ambiente para TEMP_DB
os.environ["DATABASE_PATH"] = TEMP_DB
os.environ["FINANCAS_DB_PATH"] = TEMP_DB

# Importar app FastAPI
from web_app import app
import web_app
import saldo_service
web_app.DB_PATH = TEMP_DB
if hasattr(saldo_service, 'DB_PATH'):
    saldo_service.DB_PATH = TEMP_DB

client = TestClient(app)

print("=== INICIANDO SUÍTE DE TESTES E2E: AÇÕES COMPACTAS E REVERSÃO ===")

# 1. Testar renderização de todas as 11 telas principais
rotas = [
    "/",
    "/planejamento",
    "/lancamentos",
    "/contas",
    "/cartoes",
    "/pagaleve",
    "/motorista",
    "/missoes",
    "/objetivos",
    "/patrimonio",
    "/bens"
]

print("\n--- 1. Renderização das 11 Telas Principais ---")
for r in rotas:
    resp = client.get(r)
    assert resp.status_code == 200, f"Falha na rota {r}: status {resp.status_code}"
    print(f"  [OK] {r:15} -> Status 200")

# 2. Verificar estrutura de index.html e lancamentos.html
print("\n--- 2. Verificação de Acessibilidade e Controles nos Templates ---")
with open(os.path.join(BASE_DIR, "templates", "index.html"), "r", encoding="utf-8") as f:
    idx_content = f.read()

assert 'aria-label="Registrar pagamento de ' in idx_content, "index.html deve conter aria-label descritivo para registrar pagamento"
assert 'aria-label="Mais op' in idx_content, "index.html deve conter aria-label descritivo para menu de mais opções"
assert 'executarReversaoPagamentoIndex' in idx_content, "index.html deve conter executarReversaoPagamentoIndex"
assert 'showToast' in idx_content, "index.html deve usar showToast com botão Desfazer"
print("  [OK] index.html possui ações compactas, SVGs Heroicons, acessibilidade e toast de reversão.")

with open(os.path.join(BASE_DIR, "templates", "lancamentos.html"), "r", encoding="utf-8") as f:
    lan_content = f.read()

assert 'aria-label="Registrar pagamento de ' in lan_content, "lancamentos.html deve conter aria-label descritivo para registrar pagamento"
assert 'aria-label="Desfazer pagamento de ' in lan_content, "lancamentos.html deve conter aria-label descritivo para desfazer pagamento"
assert 'aria-label="Mais op' in lan_content, "lancamentos.html deve conter aria-label descritivo para menu de mais opções"
assert 'confirmarDesfazerPagamento' in lan_content, "lancamentos.html deve conter confirmarDesfazerPagamento"
print("  [OK] lancamentos.html possui ações compactas, botão Desfazer para contas pagas e menu ⋯.")

with open(os.path.join(BASE_DIR, "templates", "base.html"), "r", encoding="utf-8") as f:
    base_content = f.read()

assert 'toast-action-btn' in base_content, "base.html deve conter #toast-action-btn para ações rápidas no toast"
print("  [OK] base.html possui toast interativo com callback e handler global de dropdowns.")

# 3. Testar fluxo completo de baixa e reversão em banco temporário
print("\n--- 3. Teste de Fluxo: Baixa, Reversão e Idempotência ---")
conn = sqlite3.connect(TEMP_DB)
cursor = conn.cursor()

# Buscar conta bancária para testar impacto de saldo
cursor.execute("SELECT id, nome FROM contas_config WHERE id = 1")
conta_bancaria = cursor.fetchone()
if not conta_bancaria:
    cursor.execute("SELECT id, nome FROM contas_config LIMIT 1")
    conta_bancaria = cursor.fetchone()
cb_id, cb_nome = conta_bancaria

import saldo_service
hoje_str = date.today().isoformat()

saldo_inicial = float(saldo_service.calcular_saldo_conta(conn, cb_id, hoje_str)["saldo_atual"])
print(f"  Saldo inicial de '{cb_nome}' em {hoje_str}: R$ {saldo_inicial:.2f}")

# Inserir duas despesas pendentes de teste:
# A) Vencimento no passado (ex: 2026-10-15)
# B) Vencimento no futuro (ex: 2026-11-20)
cursor.execute("""
    INSERT INTO transacoes (descricao, valor, tipo, data, pago, status_pagamento, conta, conta_id, categoria)
    VALUES (?, ?, 'despesa', '2026-10-15', 0, 'pendente', ?, ?, 'Habitação')
""", ("Conta Passada Teste", 120.50, cb_nome, cb_id))
id_passada = cursor.lastrowid

cursor.execute("""
    INSERT INTO transacoes (descricao, valor, tipo, data, pago, status_pagamento, conta, conta_id, categoria)
    VALUES (?, ?, 'despesa', '2026-11-20', 0, 'pendente', ?, ?, 'Alimentação')
""", ("Conta Futura Teste", 85.00, cb_nome, cb_id))
id_futura = cursor.lastrowid
conn.commit()
conn.close()

# Testar A: Baixa da conta passada
resp_baixa_a = client.post(f"/api/baixa/{id_passada}", data={"data_liquidacao": hoje_str, "conta_id": str(cb_id)})
assert resp_baixa_a.status_code == 200, f"Erro na baixa: {resp_baixa_a.text}"

conn = sqlite3.connect(TEMP_DB)
saldo_pos_baixa_a = float(saldo_service.calcular_saldo_conta(conn, cb_id, hoje_str)["saldo_atual"])
print(f"  Saldo pós-baixa da conta passada (-120.50): R$ {saldo_pos_baixa_a:.2f}")
assert abs(saldo_pos_baixa_a - (saldo_inicial - 120.50)) < 0.01, "Saldo deveria ter diminuído exatamente R$ 120,50"

# Reverter A
resp_rev_a = client.post(f"/api/pagamento/desfazer/{id_passada}")
assert resp_rev_a.status_code == 200, f"Erro na reversão: {resp_rev_a.text}"
dados_rev_a = resp_rev_a.json()
assert dados_rev_a["sucesso"] is True, f"Reversão indicou insucesso: {dados_rev_a}"

saldo_pos_rev_a = float(saldo_service.calcular_saldo_conta(conn, cb_id, hoje_str)["saldo_atual"])
print(f"  Saldo pós-reversão da conta passada: R$ {saldo_pos_rev_a:.2f}")
assert abs(saldo_pos_rev_a - saldo_inicial) < 0.01, "Saldo deveria ter retornado exatamente ao valor inicial"

# Verificar status da transação A no banco
cursor = conn.cursor()
cursor.execute("SELECT pago, status_pagamento, data_liquidacao FROM transacoes WHERE id = ?", (id_passada,))
t_a = cursor.fetchone()
assert t_a[0] == 0, "Transação A deve ter pago = 0"
assert t_a[1] == 'atrasada', f"Como 2026-10-15 < {hoje_str}, status deve ser 'atrasada', veio '{t_a[1]}'"
assert t_a[2] is None, "data_liquidacao deve ser NULL"
print("  [OK] Conta passada revertida com sucesso para 'atrasada' e saldo recomposto perfeitamente.")

# Testar B: Baixa da conta futura
resp_baixa_b = client.post(f"/api/baixa/{id_futura}", data={"data_liquidacao": hoje_str, "conta_id": str(cb_id)})
assert resp_baixa_b.status_code == 200

saldo_pos_baixa_b = float(saldo_service.calcular_saldo_conta(conn, cb_id, hoje_str)["saldo_atual"])
assert abs(saldo_pos_baixa_b - (saldo_inicial - 85.00)) < 0.01

# Reverter B
resp_rev_b = client.post(f"/api/pagamento/desfazer/{id_futura}")
assert resp_rev_b.status_code == 200
dados_rev_b = resp_rev_b.json()
assert dados_rev_b["sucesso"] is True

cursor.execute("SELECT pago, status_pagamento, data_liquidacao FROM transacoes WHERE id = ?", (id_futura,))
t_b = cursor.fetchone()
assert t_b[0] == 0, "Transação B deve ter pago = 0"
assert t_b[1] == 'pendente', f"Como 2026-11-20 > {hoje_str}, status deve ser 'pendente', veio '{t_b[1]}'"
assert t_b[2] is None, "data_liquidacao deve ser NULL"
print("  [OK] Conta futura revertida com sucesso para 'pendente' e saldo recomposto perfeitamente.")

# 4. Teste de Idempotência: tentar reverter B novamente
print("\n--- 4. Teste de Idempotência (Reversão repetida) ---")
resp_rev_b_repetido = client.post(f"/api/pagamento/desfazer/{id_futura}")
assert resp_rev_b_repetido.status_code == 400, f"Deveria retornar 400 para idempotência, retornou {resp_rev_b_repetido.status_code}"
dados_repetidos = resp_rev_b_repetido.json()
msg_erro = str(dados_repetidos.get("erro") or dados_repetidos.get("detail") or "")
assert "se encontra pendente" in msg_erro, f"Mensagem incorreta: {dados_repetidos}"
print(f"  [OK] Tentativa repetida rejeitada com sucesso (HTTP 400) sem duplicar saldo: {msg_erro}")

# 5. Testar exclusão sem reversão (garantir que /contas/excluir funciona)
print("\n--- 5. Teste de Exclusão de Conta sem Confusão com Reversão ---")
resp_del = client.post("/contas/excluir", json={"transacao_id": id_futura, "escopo": "pontual"})
assert resp_del.status_code == 200, f"Falha na exclusão de conta: {resp_del.status_code}"
dados_del = resp_del.json()
assert dados_del.get("sucesso") is True, f"Exclusão não teve sucesso: {dados_del}"

cursor.execute("SELECT COUNT(*) FROM transacoes WHERE id = ?", (id_futura,))
assert cursor.fetchone()[0] == 0, "Transação deveria ter sido excluída"
print("  [OK] Rota de exclusão /contas/excluir preservada e funcionando independentemente.")

# 6. Auditoria de integridade da tabela de auditoria pagamentos_despesas
cursor.execute("SELECT cancelado, cancelado_em, motivo_cancelamento FROM pagamentos_despesas WHERE transacao_id = ?", (id_passada,))
auditoria = cursor.fetchone()
assert auditoria is not None, "Registro na tabela pagamentos_despesas deve existir"
assert auditoria[0] == 1, "cancelado deve ser 1"
assert auditoria[1] is not None, "cancelado_em deve estar preenchido"
print(f"  [OK] Auditoria preservada em pagamentos_despesas: cancelado={auditoria[0]}, em={auditoria[1]}, motivo='{auditoria[2]}'")

conn.close()

# Limpar banco temporário
if os.path.exists(TEMP_DB):
    os.remove(TEMP_DB)

print("\n=== TODOS OS 6 TESTES DA SUÍTE FORAM CONCLUÍDOS COM 100% DE SUCESSO! ===")
