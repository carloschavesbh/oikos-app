# -*- coding: utf-8 -*-
"""
Validação detalhada de:
1. Baixa de conta com vencimento passado -> Saldo reduz -> Reversão -> Saldo volta exatamente ao valor anterior.
2. Baixa de conta com vencimento futuro -> Saldo reduz -> Reversão -> Saldo volta exatamente ao valor anterior.
3. Tentativa de clique repetido / reversão duplicada -> Deve disparar ValueError sem alterar nada.
4. Histórico preservado em pagamentos_despesas (cancelado = 1).
"""
import os
import sys
import shutil
import sqlite3
from decimal import Decimal

sys.path.insert(0, os.getcwd())
import saldo_service

def test():
    temp_db = "scratch/temp_test_reversao_valida.db"
    shutil.copyfile("financas_remodelacao.db", temp_db)
    conn = sqlite3.connect(temp_db)
    cur = conn.cursor()

    # Conta 1: Vencimento Passado (CEMIG id 15, vencimento 09/10/2026, valor 132.92)
    s_inicial = saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"]
    print(f"Saldo inicial Mercado Pago: R$ {s_inicial:.2f}")

    # Baixar conta passada
    res_baixa1 = saldo_service.registrar_pagamento(conn, 15, "2026-11-02", 132.92, 1)
    s_apos_baixa1 = saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"]
    print(f"Saldo pós-baixa conta passada: R$ {s_apos_baixa1:.2f}")
    assert s_apos_baixa1 == s_inicial - Decimal("132.92"), f"Erro no saldo pós-baixa: esperado {s_inicial - Decimal('132.92')}, obteve {s_apos_baixa1}"

    # Reverter conta passada
    res_rev1 = saldo_service.desfazer_pagamento_transacao(conn, 15, motivo="Cancelamento acidental")
    s_apos_rev1 = saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"]
    print(f"Saldo pós-reversão conta passada: R$ {s_apos_rev1:.2f}")
    assert s_apos_rev1 == s_inicial, f"Erro no saldo pós-reversão: esperado {s_inicial}, obteve {s_apos_rev1}"

    # Tentar reverter novamente (deve falhar por idempotência)
    try:
        saldo_service.desfazer_pagamento_transacao(conn, 15)
        assert False, "Deveria ter falhado na reversão repetida"
    except ValueError as e:
        print("Idempotência confirmada na segunda reversão:", e)

    # Conta 2: Vencimento Futuro (id 44 ou qualquer conta de novembro pendente)
    cur.execute("SELECT id, descricao, valor, data FROM transacoes WHERE tipo = 'despesa' AND (pago = 0 OR pago IS NULL) AND data >= '2026-11-02' LIMIT 1")
    row_futura = cur.fetchone()
    print("Conta futura encontrada:", row_futura)
    tid_futura = row_futura[0]
    val_futura = Decimal(str(row_futura[2]))

    # Baixar conta futura
    saldo_service.registrar_pagamento(conn, tid_futura, "2026-11-02", float(val_futura), 1)
    s_apos_baixa2 = saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"]
    print(f"Saldo pós-baixa conta futura: R$ {s_apos_baixa2:.2f}")
    assert s_apos_baixa2 == s_inicial - val_futura, f"Erro saldo conta futura: esperado {s_inicial - val_futura}, obteve {s_apos_baixa2}"

    # Reverter conta futura
    res_rev2 = saldo_service.desfazer_pagamento_transacao(conn, tid_futura, motivo="Desfazer pagamento teste")
    s_apos_rev2 = saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"]
    print(f"Saldo pós-reversão conta futura: R$ {s_apos_rev2:.2f}")
    assert s_apos_rev2 == s_inicial, f"Erro saldo pós reversão futura: esperado {s_inicial}, obteve {s_apos_rev2}"

    # Validar histórico em pagamentos_despesas
    cur.execute("SELECT COUNT(*) FROM pagamentos_despesas WHERE transacao_id = ? AND cancelado = 1", (tid_futura,))
    cancelados_count = cur.fetchone()[0]
    print(f"Pagamentos cancelados com histórico preservado: {cancelados_count}")
    assert cancelados_count >= 1

    conn.close()
    if os.path.exists(temp_db):
        os.remove(temp_db)
    print("TODAS AS REGRAS FINANCEIRAS E DE REVERSÃO VALIDADAS COM SUCESSO ABSOLUTO!")

if __name__ == "__main__":
    test()

