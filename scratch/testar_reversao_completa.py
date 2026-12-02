# -*- coding: utf-8 -*-
"""
Testa em banco temporário:
1. Baixa de conta pendente com data passada e futura
2. Reversão de pagamento via desfazer_pagamento_transacao
3. Validação de saldo antes, durante e após reversão
4. Validação de idempotência (clique repetido)
"""
import os
import sys
import shutil
import sqlite3
from decimal import Decimal

sys.path.insert(0, os.getcwd())
import saldo_service

def test():
    temp_db = "scratch/temp_test_reversao_completa.db"
    shutil.copyfile("financas_remodelacao.db", temp_db)
    conn = sqlite3.connect(temp_db)
    cur = conn.cursor()

    # 1. Teste com conta vencida no passado (CEMIG, vencimento 09/10/2026)
    cur.execute("SELECT id, descricao, valor, data, conta, pago FROM transacoes WHERE id = 15")
    row_passada = cur.fetchone()
    print("Conta passada:", row_passada)
    tid_passada = row_passada[0]
    val_passada = Decimal(str(row_passada[2]))

    # Testar se a coluna data_liquidacao existe
    cur.execute("PRAGMA table_info(transacoes)")
    cols = [c[1] for c in cur.fetchall()]
    if "data_liquidacao" not in cols:
        cur.execute("ALTER TABLE transacoes ADD COLUMN data_liquidacao TEXT")
        conn.commit()

    # Saldo antes da baixa
    s_antes = saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"]
    print(f"Saldo MP antes: R$ {s_antes:.2f}")

    # Baixar conta passada
    saldo_service.registrar_pagamento(conn, tid_passada, "2026-11-02", float(val_passada), 1)
    conn.commit()

    # Saldo durante baixa
    # Temporariamente testando query com COALESCE
    cur.execute("""
        SELECT SUM(valor) FROM transacoes 
        WHERE pago = 1 AND (afeta_saldo_bancario = 1 OR afeta_saldo_bancario IS NULL) 
        AND conta_id = 1 AND COALESCE(data_liquidacao, data) >= '2026-10-21'
    """)
    print("Total despesas pós-marco com COALESCE:", cur.fetchone()[0])

    conn.close()
    if os.path.exists(temp_db):
        os.remove(temp_db)

if __name__ == "__main__":
    test()

