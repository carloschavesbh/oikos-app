# -*- coding: utf-8 -*-
import sqlite3, os, shutil
from decimal import Decimal
import saldo_service

def main():
    temp_db = 'scratch/temp_test_reversao.db'
    shutil.copyfile('financas_remodelacao.db', temp_db)
    conn = sqlite3.connect(temp_db)
    cur = conn.cursor()

    cur.execute("SELECT id, descricao, valor, data, conta, pago FROM transacoes WHERE tipo = 'despesa' AND (pago = 0 OR pago IS NULL) LIMIT 1")
    row = cur.fetchone()
    print('Despesa pendente encontrada:', row)
    tid = row[0]
    val_despesa = Decimal(str(row[2]))

    # Saldo antes da baixa
    s_antes = saldo_service.calcular_saldo_conta(conn, 1)['saldo_atual']
    print(f'Saldo Mercado Pago antes da baixa: R$ {s_antes:.2f}')

    # 1. Registrar pagamento
    res_pag = saldo_service.registrar_pagamento(conn, tid, '2026-11-02', float(val_despesa), 1)
    print('Pagamento registrado com sucesso:', res_pag)

    # Saldo apos baixa
    s_pos_pag = saldo_service.calcular_saldo_conta(conn, 1)['saldo_atual']
    print(f'Saldo Mercado Pago pos baixa: R$ {s_pos_pag:.2f}')
    assert s_pos_pag == s_antes - val_despesa, f'Saldo pós baixa incorreto: esperado {s_antes - val_despesa}, obteve {s_pos_pag}'

    # 2. Estornar pagamento
    pag_id = res_pag['pagamento_id']
    res_est = saldo_service.estornar_pagamento(conn, pag_id, 'Teste reversao pelo usuario')
    print('Estorno resultado:', res_est)

    # Saldo apos estorno
    s_pos_est = saldo_service.calcular_saldo_conta(conn, 1)['saldo_atual']
    print(f'Saldo Mercado Pago pos estorno: R$ {s_pos_est:.2f}')
    assert s_pos_est == s_antes, f'Saldo pós estorno deve ser idêntico ao saldo inicial: esperado {s_antes}, obteve {s_pos_est}'

    # Conferir se transacao voltou para pendente (pago = 0)
    cur.execute("SELECT pago, status_pagamento FROM transacoes WHERE id = ?", (tid,))
    t_after = cur.fetchone()
    print('Status transação após estorno:', t_after)
    assert t_after[0] == 0, f'pago deve ser 0, obteve {t_after[0]}'
    assert t_after[1] == 'pendente', f'status deve ser pendente, obteve {t_after[1]}'

    conn.close()
    if os.path.exists(temp_db):
        os.remove(temp_db)
    print('Sucesso absoluto no teste básico de estorno!')

if __name__ == '__main__':
    main()

