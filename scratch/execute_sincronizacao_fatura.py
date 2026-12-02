import sqlite3
import sys

sys.stdout.reconfigure(encoding='utf-8')

DB_PATH = "financas_remodelacao.db"
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()

try:
    conn.execute("BEGIN TRANSACTION")

    # 1. Limpeza dos dados simulados de Novembro/2026 e suas projeções futuras
    cur.execute("""
        DELETE FROM transacoes
        WHERE id IN (47, 48, 49)
           OR grupo_parcelamento IN ('cartao_compra_47', 'cartao_compra_48', 'cartao_compra_49')
    """)
    print(f"Linhas mockadas deletadas: {cur.rowcount}")

    # 2. Definição dos 9 lançamentos reais da fatura de 07/11/2026
    lancamentos_reais = [
        {
            "descricao": "Lava e Seca",
            "valor": 333.00,
            "data_venc": "2026-11-07",
            "data_compra": "2026-06-12",
            "categoria": "Moradia/Habitação",
            "titular": "Família",
            "numero_parcela": 5,
            "total_parcelas_compra": 6,
            "grupo_parcelamento": "cartao_40_lava_seca"
        },
        {
            "descricao": "Presente NUPOTE",
            "valor": 68.68,
            "data_venc": "2026-11-07",
            "data_compra": "2026-08-07",
            "categoria": "Outros",
            "titular": "Família",
            "numero_parcela": 3,
            "total_parcelas_compra": 3,
            "grupo_parcelamento": "cartao_40_nupote"
        },
        {
            "descricao": "Empréstimo pagamento de contas",
            "valor": 211.30,
            "data_venc": "2026-11-07",
            "data_compra": "2026-08-14",
            "categoria": "Empréstimos",
            "titular": "Carlos",
            "numero_parcela": 1,
            "total_parcelas_compra": 1,
            "grupo_parcelamento": None
        },
        {
            "descricao": "Internet Banda Larga",
            "valor": 127.70,
            "data_venc": "2026-11-07",
            "data_compra": "2026-10-06",
            "categoria": "Habitação",
            "titular": "Família",
            "numero_parcela": 1,
            "total_parcelas_compra": 1,
            "grupo_parcelamento": None
        },
        {
            "descricao": "Empréstimo Cartão Juros",
            "valor": 81.27,
            "data_venc": "2026-11-07",
            "data_compra": "2026-10-07",
            "categoria": "Juros/Encargos",
            "titular": "Carlos",
            "numero_parcela": 1,
            "total_parcelas_compra": 1,
            "grupo_parcelamento": None
        },
        {
            "descricao": "Empréstimo Cartão",
            "valor": 570.00,
            "data_venc": "2026-11-07",
            "data_compra": "2026-10-07",
            "categoria": "Empréstimos",
            "titular": "Carlos",
            "numero_parcela": 1,
            "total_parcelas_compra": 1,
            "grupo_parcelamento": None
        },
        {
            "descricao": "Venvanse",
            "valor": 231.17,
            "data_venc": "2026-11-07",
            "data_compra": "2026-10-13",
            "categoria": "Medicamentos / Saúde",
            "titular": "Carlos",
            "numero_parcela": 1,
            "total_parcelas_compra": 1,
            "grupo_parcelamento": None
        },
        {
            "descricao": "Juros Empréstimo cartão",
            "valor": 32.00,
            "data_venc": "2026-11-07",
            "data_compra": "2026-10-13",
            "categoria": "Juros/Encargos",
            "titular": "Carlos",
            "numero_parcela": 1,
            "total_parcelas_compra": 1,
            "grupo_parcelamento": None
        },
        {
            "descricao": "Empréstimo cartão Crédito",
            "valor": 280.00,
            "data_venc": "2026-11-07",
            "data_compra": "2026-10-13",
            "categoria": "Empréstimos",
            "titular": "Carlos",
            "numero_parcela": 1,
            "total_parcelas_compra": 1,
            "grupo_parcelamento": None
        }
    ]

    total_inserido = 0.0
    for item in lancamentos_reais:
        cur.execute("""
            INSERT INTO transacoes (
                data, descricao, valor, tipo, categoria, conta, conta_id,
                pago, afeta_saldo_bancario, status_pagamento, titular,
                numero_parcela, total_parcelas_compra, grupo_parcelamento,
                ref_externa, juros, desconto
            ) VALUES (
                ?, ?, ?, 'despesa', ?, 'Cartão Inter Aparecida', 40,
                0, 0, 'pendente', ?,
                ?, ?, ?,
                ?, 0.0, 0.0
            )
        """, (
            item["data_venc"],
            item["descricao"],
            item["valor"],
            item["categoria"],
            item["titular"],
            item["numero_parcela"],
            item["total_parcelas_compra"],
            item["grupo_parcelamento"],
            f"data_compra:{item['data_compra']}"
        ))
        total_inserido += item["valor"]

    # Também inserir a parcela 6/6 de Lava e Seca em 2026-12-07 para integridade da série
    cur.execute("""
        INSERT INTO transacoes (
            data, descricao, valor, tipo, categoria, conta, conta_id,
            pago, afeta_saldo_bancario, status_pagamento, titular,
            numero_parcela, total_parcelas_compra, grupo_parcelamento,
            ref_externa, juros, desconto
        ) VALUES (
            '2026-12-07', 'Lava e Seca', 333.00, 'despesa', 'Moradia/Habitação', 'Cartão Inter Aparecida', 40,
            0, 0, 'pendente', 'Família',
            6, 6, 'cartao_40_lava_seca',
            'data_compra:2026-06-12', 0.0, 0.0
        )
    """)

    conn.commit()
    print(f"Sucesso! 9 lançamentos reais inseridos para Novembro/2026 (Total: R$ {total_inserido:.2f}).")
    print("Parcela 6/6 de Dezembro/2026 registrada para integridade.")

except Exception as e:
    conn.rollback()
    print("Erro durante a execução:", e)
    sys.exit(1)
finally:
    conn.close()

