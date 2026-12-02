import sys
sys.path.insert(0, ".")
import sqlite3
from web_app import obter_caminho_banco
import saldo_service

conn = sqlite3.connect(obter_caminho_banco())
cur = conn.cursor()

# ID 2629 é a parcela de R$ 26.54 do Paga Leve
tid = 2629
conta_id = 1 # Mercado Pago

cur.execute("SELECT id, descricao, valor, pago, status_pagamento FROM transacoes WHERE id = ?", (tid,))
t_antes = cur.fetchone()
print("Transação ANTES:", t_antes)

saldo_antes = float(saldo_service.calcular_saldo_conta(conn, conta_id)["saldo_atual"])
print(f"Saldo Mercado Pago ANTES: R$ {saldo_antes:.2f}")

# 1. Registrar baixa com R$ 2,50 de juros (Total R$ 29,04)
juros = 2.50
desconto = 0.0
val_nominal = float(t_antes[2])
val_total = round(val_nominal + juros - desconto, 2)

res_pag = saldo_service.registrar_pagamento(
    conn=conn,
    transacao_id=tid,
    data_pagamento="2026-11-04",
    valor_pago=val_total,
    conta_id=conta_id,
    afeta_saldo_bancario=1,
    considerado_no_marco=0,
    forma_pagamento="Pix",
    observacao="Teste de baixa Paga Leve com Juros",
    tipo_ajuste_valor="juros_multa",
    valor_encargos=juros,
    valor_desconto=desconto
)
print("Resultado registrar_pagamento:", res_pag)

saldo_depois = float(saldo_service.calcular_saldo_conta(conn, conta_id)["saldo_atual"])
print(f"Saldo Mercado Pago DEPOIS da baixa: R$ {saldo_depois:.2f}")
dif_debito = round(saldo_antes - saldo_depois, 2)
print(f"Diferença debitada do saldo: R$ {dif_debito:.2f} (Esperado: R$ {val_total:.2f})")
assert dif_debito == val_total, f"Erro no débito: esperado {val_total}, obtido {dif_debito}"

cur.execute("SELECT id, descricao, valor, pago, status_pagamento, valor_pago, juros, desconto FROM transacoes WHERE id = ?", (tid,))
t_paga = cur.fetchone()
print("Transação DEPOIS da baixa:", t_paga)
assert t_paga[3] == 1, "Transação deveria estar com pago = 1"
assert t_paga[5] == 29.04, f"valor_pago deveria ser 29.04, obtido {t_paga[5]}"
assert t_paga[6] == 2.50, f"juros deveria ser 2.50, obtido {t_paga[6]}"

# 2. Testar reversão (desfazer baixa)
res_desfazer = saldo_service.desfazer_pagamento_transacao(conn, tid, motivo="Teste reversão juros")
print("Resultado desfazer:", res_desfazer)

saldo_revertido = float(saldo_service.calcular_saldo_conta(conn, conta_id)["saldo_atual"])
print(f"Saldo Mercado Pago APÓS reversão: R$ {saldo_revertido:.2f} (Esperado: R$ {saldo_antes:.2f})")
assert round(saldo_revertido, 2) == round(saldo_antes, 2), f"Erro na reversão de saldo: esperado {saldo_antes}, obtido {saldo_revertido}"

cur.execute("SELECT id, descricao, valor, pago, status_pagamento, valor_pago, juros, desconto FROM transacoes WHERE id = ?", (tid,))
t_revertida = cur.fetchone()
print("Transação APÓS reversão:", t_revertida)
assert t_revertida[3] == 0, "Transação deveria ter voltado a pago = 0"
assert t_revertida[5] is None, "valor_pago deveria ter voltado a None"
assert t_revertida[6] == 0.0, "juros deveria ter voltado a 0.0"

conn.close()
print("\n[SUCESSO ABSOLUTO] Validação de baixa com juros e reversão passou com 100% de precisão contábil!")

