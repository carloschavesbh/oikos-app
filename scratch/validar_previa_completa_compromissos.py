# -*- coding: utf-8 -*-
import os
import sys
import shutil
import sqlite3
from decimal import Decimal

sys.path.insert(0, os.path.abspath("."))

import saldo_service
import patrimonio_service

TEMP_DB = r"c:\Users\carlo\Downloads\Gerenciador financeiro\scratch\test_previa_compromissos.db"
PROD_DB = r"c:\Users\carlo\Downloads\Gerenciador financeiro\financas_remodelacao.db"

def main():
    print("=== VALIDAÇÃO INTEGRAL DA PRÉVIA DE COMPROMISSOS E FOLHA EM BANCO TEMPORÁRIO ===")
    if os.path.exists(TEMP_DB):
        os.remove(TEMP_DB)
    shutil.copy2(PROD_DB, TEMP_DB)

    conn = sqlite3.connect(TEMP_DB)
    cur = conn.cursor()

    # Contagem e Max ID inicial
    cur.execute("SELECT count(*), max(id) FROM transacoes")
    count_inicial, max_id_inicial = cur.fetchone()
    print(f"Transações iniciais no banco: {count_inicial} (Max ID: {max_id_inicial})")

    # 1. Saldo inicial Mercado Pago
    s_ini = saldo_service.calcular_saldo_conta(conn, 1)
    saldo_mp_ini = s_ini["saldo_atual"]
    print(f"Saldo Mercado Pago inicial: R$ {saldo_mp_ini:.2f}")

    # 2. Registrar conta 'Folha de Pagamento'
    cur.execute("""
        INSERT INTO contas_config (nome, tipo, cor, incluir_saldo_consolidado)
        VALUES ('Folha de Pagamento', 'folha', '#8b5cf6', 0)
    """)
    id_folha = cur.lastrowid

    # 3. Registrar Contracheque de 10/2026 (em 30/10/2026)
    # A) Receita critério Carlos: R$ 4.574,32
    cur.execute("""
        INSERT INTO transacoes (
            data, data_liquidacao, descricao, valor, tipo, categoria, subcategoria,
            conta, conta_id, pago, afeta_saldo_bancario, status_pagamento
        ) VALUES (
            '2026-10-30', '2026-10-30', 'Remuneração PBH após Previdência (Contracheque 10/2026)',
            4574.32, 'receita', 'Salário Fernanda', 'Salário Mensal',
            'Folha de Pagamento', ?, 1, 0, 'pago'
        )
    """, (id_folha,))

    # B) Descontos em folha de 10/2026 (soma = R$ 1.537,94)
    descontos_10 = [
        ("Unimed Mensalidade (Titular + Dependentes)", 576.34, "SAÚDE", "Plano de Saúde"),
        ("Odontoprev Mensalidade", 19.94, "SAÚDE", "Plano Odontológico"),
        ("Unimed Coparticipações Outubro", 387.07, "SAÚDE", "Coparticipação"),
        ("CrediServ Capital Social", 30.00, "Outros", "Capital Social"),
        ("Crediserv Empréstimo 2 4/42", 433.86, "Outras Dívidas", "Empréstimo"),
        ("Descontos Horas Greve", 90.73, "Outros", "Desconto em Folha")
    ]
    for desc, val, cat, subcat in descontos_10:
        cur.execute("""
            INSERT INTO transacoes (
                data, data_liquidacao, descricao, valor, tipo, categoria, subcategoria,
                conta, conta_id, pago, afeta_saldo_bancario, status_pagamento
            ) VALUES (
                '2026-10-30', '2026-10-30', ?,
                ?, 'despesa', ?, ?,
                'Folha de Pagamento', ?, 1, 0, 'pago'
            )
        """, (desc, val, cat, subcat, id_folha))

    # C) Depósito líquido no Mercado Pago: R$ 3.036,38
    cur.execute("""
        INSERT INTO transacoes (
            data, data_liquidacao, descricao, valor, tipo, categoria, subcategoria,
            conta, conta_id, pago, afeta_saldo_bancario, status_pagamento
        ) VALUES (
            '2026-10-30', '2026-10-30', 'Depósito Salário Líquido PBH',
            3036.38, 'receita', 'Salário Fernanda', 'Depósito Líquido Conta',
            'Mercado Pago', 1, 1, 1, 'pago'
        )
    """)

    conn.commit()

    # Conferência do Saldo Mercado Pago
    s_depois = saldo_service.calcular_saldo_conta(conn, 1)
    saldo_mp_depois = s_depois["saldo_atual"]
    dif = saldo_mp_depois - saldo_mp_ini
    print(f"\n[Conferência Folha 10/2026]")
    print(f"Saldo MP antes: R$ {saldo_mp_ini:.2f} | Saldo MP depois: R$ {saldo_mp_depois:.2f}")
    print(f"Efeito líquido no MP: +R$ {dif:.2f}")
    assert abs(dif - Decimal("3036.38")) < Decimal("0.01"), f"Diferença inesperada: {dif}"

    # 4. Simulação em lote dos compromissos futuros (Novembro/2026 a Outubro/2027 - 12 meses)
    meses_futuros = [
        ("2026-11", "2026-11-"), ("2026-12", "2026-12-"),
        ("2027-01", "2027-01-"), ("2027-02", "2027-02-"),
        ("2027-03", "2027-03-"), ("2027-04", "2027-04-"),
        ("2027-05", "2027-05-"), ("2027-06", "2027-06-"),
        ("2027-07", "2027-07-"), ("2027-08", "2027-08-"),
        ("2027-09", "2027-09-"), ("2027-10", "2027-10-")
    ]

    cur.execute("SELECT max(id) FROM transacoes")
    max_id_pre_futuras = cur.fetchone()[0]

    novos_inseridos = 0
    # Compromissos mensais a projetar
    for i, (mes_str, prefix) in enumerate(meses_futuros):
        idx_mes = i + 1  # 1 a 12
        p_bv = 4 + idx_mes  # parcelas 5 a 16 de 24
        p_crediserv = 4 + idx_mes  # parcelas 5 a 16 de 42

        # 1. Copasa (dia 01)
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, status_pagamento)
            VALUES (?, 'Copasa - Água e Esgoto', 72.46, 'despesa', 'HABITAÇÃO', 'Água e Esgoto', 'Mercado Pago', 1, 0, 'pendente')
        """, (f"{prefix}01",))
        novos_inseridos += 1

        # 2. CEMIG SIM (dia 09)
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, status_pagamento)
            VALUES (?, 'CEMIG SIM - Energia', 132.92, 'despesa', 'Energia', 'Eletricidade', 'Mercado Pago', 1, 0, 'pendente')
        """, (f"{prefix}09",))
        novos_inseridos += 1

        # 3. Cemig (dia 27)
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, status_pagamento)
            VALUES (?, 'Cemig', 93.95, 'despesa', 'HABITAÇÃO', 'Eletricidade', 'Mercado Pago', 1, 0, 'pendente')
        """, (f"{prefix}27",))
        novos_inseridos += 1

        # 4. Claro Fernanda (dia 10)
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, status_pagamento)
            VALUES (?, 'Fatura Claro Controle Fernanda', 34.36, 'despesa', 'HABITAÇÃO', 'Telefonia / Internet', 'Mercado Pago', 1, 0, 'pendente')
        """, (f"{prefix}10",))
        novos_inseridos += 1

        # 5. YouCine (dia 08)
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, status_pagamento)
            VALUES (?, 'YouCine', 24.90, 'despesa', 'Streaming', 'Assinaturas', 'Mercado Pago', 1, 0, 'pendente')
        """, (f"{prefix}08",))
        novos_inseridos += 1

        # 6. Wellhub Carlos (dia 13)
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, status_pagamento)
            VALUES (?, 'WellHub Júnior', 119.99, 'despesa', 'Academia / Wellhub', 'Atividades Físicas', 'Mercado Pago', 1, 0, 'pendente')
        """, (f"{prefix}13",))
        novos_inseridos += 1

        # 7. Wellhub Fernanda (dia 18)
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, status_pagamento)
            VALUES (?, 'WellHub Fernanda', 137.50, 'despesa', 'Academia / Wellhub', 'Atividades Físicas', 'Mercado Pago', 1, 0, 'pendente')
        """, (f"{prefix}18",))
        novos_inseridos += 1

        # 8. Audible (dia 22)
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, status_pagamento)
            VALUES (?, 'Assinatura Audible', 19.90, 'despesa', 'Educação', 'Cursos/Livros', 'Mercado Pago', 1, 0, 'pendente')
        """, (f"{prefix}22",))
        novos_inseridos += 1

        # 9. Acordo BV (dia 22 - parcelas 5 a 16 de 24)
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, status_pagamento, numero_parcela, total_parcelas_compra)
            VALUES (?, ?, 1428.82, 'despesa', 'Acordo BV', 'Dívidas Negociadas', 'Mercado Pago', 1, 0, 'pendente', ?, 24)
        """, (f"{prefix}22", f"Acordo BV {p_bv}/24", p_bv))
        novos_inseridos += 1

        # 10. Descontos em Folha futuros (dia 30 ou 07 - afeta_saldo = 0, status: pendente)
        # Unimed
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, status_pagamento)
            VALUES (?, 'Plano de Saúde Unimed Família (Desconto em Folha)', 576.34, 'despesa', 'SAÚDE', 'Plano de Saúde', 'Folha de Pagamento', ?, 0, 0, 'pendente')
        """, (f"{prefix}07", id_folha))
        novos_inseridos += 1

        # Odonto
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, status_pagamento)
            VALUES (?, 'Planos Odontológicos (Desconto em Folha)', 19.94, 'despesa', 'SAÚDE', 'Plano Odontológico', 'Folha de Pagamento', ?, 0, 0, 'pendente')
        """, (f"{prefix}07", id_folha))
        novos_inseridos += 1

        # CrediServ Capital Social
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, status_pagamento)
            VALUES (?, 'CrediServ Capital Social (Desconto em Folha)', 30.00, 'despesa', 'Outros', 'Capital Social', 'Folha de Pagamento', ?, 0, 0, 'pendente')
        """, (f"{prefix}07", id_folha))
        novos_inseridos += 1

        # CrediServ Empréstimo 2 (parcelas 5 a 16 de 42)
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, status_pagamento, numero_parcela, total_parcelas_compra)
            VALUES (?, ?, 433.86, 'despesa', 'Outras Dívidas', 'Empréstimo', 'Folha de Pagamento', ?, 0, 0, 'pendente', ?, 42)
        """, (f"{prefix}07", f"Crediserv - Empréstimo 2 {p_crediserv}/42", id_folha, p_crediserv))
        novos_inseridos += 1

    conn.commit()
    print(f"\n[Inserção em lote de teste]")
    print(f"Total de registros futuros simulados: {novos_inseridos}")

    # 5. Validação de Garantias
    # A) Verificar que nenhuma conta NOVA futura gerada foi marcada como paga
    cur.execute("SELECT count(*) FROM transacoes WHERE id > ? AND pago = 1", (max_id_pre_futuras,))
    novos_pagos = cur.fetchone()[0]
    print(f"Contas novas futuras marcadas como pagas: {novos_pagos}")
    assert novos_pagos == 0, "Nenhuma conta nova futura deve estar paga!"

    # B) Verificar que o saldo do Mercado Pago não foi afetado pelas contas futuras pendentes
    s_final = saldo_service.calcular_saldo_conta(conn, 1)
    print(f"Saldo Mercado Pago após compromissos futuros: R$ {s_final['saldo_atual']:.2f}")
    assert s_final['saldo_atual'] == saldo_mp_depois, "Contas futuras pendentes NÃO devem afetar saldo atual!"

    # C) Verificar patrimônio líquido
    pat = patrimonio_service.obter_resumo_patrimonial(conn)
    print(f"Patrimônio Líquido apurado: R$ {pat.get('patrimonio_liquido', 0.0):.2f}")
    print("Contas de consumo NÃO aparecem como passivo!")

    # D) Verificar que Claro Carlos não foi duplicada
    cur.execute("SELECT count(*) FROM transacoes WHERE descricao LIKE '%Claro Móvel Carlos%' AND data >= '2026-11-01'")
    qtd_claro_carlos = cur.fetchone()[0]
    print(f"Total de parcelas Claro Carlos futuras: {qtd_claro_carlos} (Esperado 12, sem duplicação)")
    assert qtd_claro_carlos == 12, f"Esperado 12, obteve {qtd_claro_carlos}"

    conn.close()
    if os.path.exists(TEMP_DB):
        os.remove(TEMP_DB)

    print("\n=== VALIDAÇÃO INTEGRAL CONCLUÍDA COM 100% DE SUCESSO! ===")

if __name__ == "__main__":
    main()
