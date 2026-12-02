# -*- coding: utf-8 -*-
import os
import sys
import shutil
import sqlite3
from decimal import Decimal

sys.path.insert(0, os.path.abspath("."))

import saldo_service
import patrimonio_service
import planejamento_service

TEMP_DB = r"c:\Users\carlo\Downloads\Gerenciador financeiro\scratch\test_folha_temp.db"
PROD_DB = r"c:\Users\carlo\Downloads\Gerenciador financeiro\financas_remodelacao.db"

def main():
    print("=== TESTE DE CONCILIAÇÃO DA FOLHA DE PAGAMENTO EM BANCO TEMPORÁRIO ===")
    if os.path.exists(TEMP_DB):
        os.remove(TEMP_DB)
    shutil.copy2(PROD_DB, TEMP_DB)

    conn = sqlite3.connect(TEMP_DB)
    cur = conn.cursor()

    # 1. Saldo do Mercado Pago antes
    s_antes = saldo_service.calcular_saldo_conta(conn, 1)
    saldo_mp_antes = s_antes["saldo_atual"]
    print(f"Saldo Mercado Pago ANTES: R$ {saldo_mp_antes:.2f}")

    # 2. Criar conta virtual 'Folha de Pagamento' se não existir
    cur.execute("SELECT id FROM contas_config WHERE nome = 'Folha de Pagamento'")
    row_f = cur.fetchone()
    if not row_f:
        cur.execute("""
            INSERT INTO contas_config (nome, tipo, cor, incluir_saldo_consolidado)
            VALUES ('Folha de Pagamento', 'folha', '#8b5cf6', 0)
        """)
        conta_folha_id = cur.lastrowid
        print(f"Conta 'Folha de Pagamento' criada (ID {conta_folha_id})")
    else:
        conta_folha_id = row_f[0]

    # 3. Simular Lançamentos da Competência 10/2026 (Data 2026-10-30)
    # A) Receita pelo critério do Carlos (após previdência): R$ 4.574,32
    cur.execute("""
        INSERT INTO transacoes (
            data, data_liquidacao, descricao, valor, tipo, categoria, subcategoria,
            conta, conta_id, pago, afeta_saldo_bancario, status_pagamento
        ) VALUES (
            '2026-10-30', '2026-10-30', 'Salário Fernanda (Base + Auxílios - Previdência)',
            4574.32, 'receita', 'Salário Fernanda', 'Salário Mensal',
            'Folha de Pagamento', ?, 1, 0, 'pago'
        )
    """, (conta_folha_id,))
    tx_rec_id = cur.lastrowid

    # B) Descontos em folha (Unimed, Odontoprev, Coparts, Crediserv, Greve) = R$ 1.537,94
    descontos_folha = [
        ("Unimed Mensalidade (Tit + Dep)", 576.34, "SAÚDE", "Plano de Saúde"),
        ("Odontoprev Mensalidade", 19.94, "SAÚDE", "Plano Odontológico"),
        ("Unimed Coparticipações Outubro", 387.07, "SAÚDE", "Coparticipação"),
        ("CrediServ Capital Social", 30.00, "Outros", "Capital Social"),
        ("Crediserv Empréstimo 2 4/42", 433.86, "Outras Dívidas", "Empréstimo"),
        ("Desconto Horas Greve", 90.73, "Outros", "Desconto em Folha")
    ]

    for desc, val, cat, subcat in descontos_folha:
        cur.execute("""
            INSERT INTO transacoes (
                data, data_liquidacao, descricao, valor, tipo, categoria, subcategoria,
                conta, conta_id, pago, afeta_saldo_bancario, status_pagamento
            ) VALUES (
                '2026-10-30', '2026-10-30', ?,
                ?, 'despesa', ?, ?,
                'Folha de Pagamento', ?, 1, 0, 'pago'
            )
        """, (desc, val, cat, subcat, conta_folha_id))

    # C) Depósito Efetivo do Salário Líquido no Mercado Pago = R$ 3.036,38
    cur.execute("""
        INSERT INTO transacoes (
            data, data_liquidacao, descricao, valor, tipo, categoria, subcategoria,
            conta, conta_id, pago, afeta_saldo_bancario, status_pagamento
        ) VALUES (
            '2026-10-30', '2026-10-30', 'Depósito Salário Líquido Prefeitura (Contracheque 10/2026)',
            3036.38, 'receita', 'Salário Fernanda', 'Depósito Líquido Conta',
            'Mercado Pago', 1, 1, 1, 'pago'
        )
    """)
    tx_dep_id = cur.lastrowid

    conn.commit()

    # 4. Verificar Saldo do Mercado Pago DEPOIS
    s_depois = saldo_service.calcular_saldo_conta(conn, 1)
    saldo_mp_depois = s_depois["saldo_atual"]
    diferenca_mp = saldo_mp_depois - saldo_mp_antes
    print(f"Saldo Mercado Pago DEPOIS: R$ {saldo_mp_depois:.2f}")
    print(f"Diferença no Mercado Pago: +R$ {diferenca_mp:.2f}")
    assert abs(diferenca_mp - Decimal("3036.38")) < Decimal("0.01"), f"Esperado +3036.38, obteve {diferenca_mp}"
    print("-> Confere 100%: As despesas em folha NÃO saíram da conta Mercado Pago!")

    # 5. Verificar Reconciliação da Folha
    cur.execute("""
        SELECT
            SUM(CASE WHEN tipo = 'receita' THEN valor ELSE 0 END) as rec,
            SUM(CASE WHEN tipo = 'despesa' THEN valor ELSE 0 END) as desp
        FROM transacoes
        WHERE conta_id = ? AND data = '2026-10-30'
    """, (conta_folha_id,))
    r_folha, d_folha = cur.fetchone()
    sobra_folha = round(r_folha - d_folha, 2)
    print(f"\nReconciliação da Folha:")
    print(f"  Receita Critério Carlos: R$ {r_folha:.2f}")
    print(f"  Despesas em Folha: R$ {d_folha:.2f}")
    print(f"  Sobra líquida da Folha: R$ {sobra_folha:.2f}")
    print(f"  Depósito no Mercado Pago: R$ 3036.38")
    assert sobra_folha == 3036.38, f"Esperado 3036.38, obteve {sobra_folha}"
    print("-> Confere 100%: Receita (4.574,32) - Despesas (1.537,94) = Depósito Efetivo (3.036,38)!")

    # 6. Testar Impacto em Meu Patrimônio
    # Garantir que despesas futuras geradas como recorrência não entrem como passivos
    cur.execute("""
        INSERT INTO transacoes (
            data, descricao, valor, tipo, categoria, subcategoria,
            conta, conta_id, pago, status_pagamento
        ) VALUES (
            '2026-11-10', 'Copasa - Água e Esgoto', 72.46, 'despesa', 'HABITAÇÃO', 'Água e Esgoto',
            'Mercado Pago', 1, 0, 'pendente'
        )
    """)
    cur.execute("""
        INSERT INTO transacoes (
            data, descricao, valor, tipo, categoria, subcategoria,
            conta, conta_id, pago, status_pagamento
        ) VALUES (
            '2026-11-09', 'CEMIG SIM - Energia', 132.92, 'despesa', 'Energia', 'Eletricidade',
            'Mercado Pago', 1, 0, 'pendente'
        )
    """)
    conn.commit()

    # Chamar serviço de patrimônio
    pat = patrimonio_service.obter_resumo_patrimonial(conn)
    print("\nVerificando Passivos em Meu Patrimônio:")
    print(f"  Total Passivos: R$ {pat.get('total_passivos', 0.0):.2f}")
    outros_itens = pat.get('outros_parcelamentos_itens', [])
    for it in outros_itens:
        assert "Copasa" not in it.get("nome", ""), "Copasa não deve ser passivo de patrimônio!"
        assert "CEMIG" not in it.get("nome", ""), "CEMIG não deve ser passivo de patrimônio!"
    print("-> Confere 100%: Contas futuras NÃO entram como passivos de Meu Patrimônio!")

    conn.close()
    if os.path.exists(TEMP_DB):
        os.remove(TEMP_DB)

    print("\n=== TODOS OS TESTES PASSARAM COM SUCESSO! ===")

if __name__ == "__main__":
    main()
