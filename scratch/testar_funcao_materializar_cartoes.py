import sqlite3
import datetime
import calendar
import re

def materializar_parcelas_futuras_cartao(conn: sqlite3.Connection) -> int:
    """Garante de forma 100% idempotente que as parcelas futuras de compras parceladas no cartão de crédito existam no banco."""
    cur = conn.cursor()
    inseridas = 0

    # 1. Atribui grupo_parcelamento único às compras de cartão existentes que ainda não tenham
    cur.execute("""
        SELECT id, grupo_parcelamento FROM transacoes
        WHERE (conta_id IN (SELECT id FROM cartoes) OR conta IN (SELECT nome FROM cartoes))
          AND tipo = 'despesa'
          AND total_parcelas_compra > 1
          AND (grupo_parcelamento IS NULL OR grupo_parcelamento = '')
    """)
    for r in cur.fetchall():
        tid = r[0]
        cur.execute("UPDATE transacoes SET grupo_parcelamento = ? WHERE id = ?", (f"cartao_compra_{tid}", tid))
    conn.commit()

    # 2. Busca todas as compras base de cartão
    cur.execute("""
        SELECT id, data, descricao, valor, categoria, subcategoria, conta, conta_id, titular, numero_parcela, total_parcelas_compra, grupo_parcelamento
        FROM transacoes
        WHERE (conta_id IN (SELECT id FROM cartoes) OR conta IN (SELECT nome FROM cartoes))
          AND tipo = 'despesa'
          AND total_parcelas_compra > 1
          AND numero_parcela IS NOT NULL
        ORDER BY id ASC
    """)
    compras = cur.fetchall()

    for c in compras:
        cid_tr = c["id"]
        num_base = int(c["numero_parcela"])
        tot_parc = int(c["total_parcelas_compra"])
        grp = c["grupo_parcelamento"] or f"cartao_compra_{cid_tr}"
        if num_base >= tot_parc:
            continue

        try:
            dt_base = datetime.datetime.strptime(str(c["data"])[:10], "%Y-%m-%d").date()
        except Exception:
            continue
        dia_venc = dt_base.day

        desc_raw = str(c["descricao"] or "").strip()
        desc_base = re.sub(r'\s*[-•]\s*Parcela\s*\d+/\d+', '', desc_raw, flags=re.IGNORECASE)
        desc_base = re.sub(r'\s*\(\d+/\d+\)', '', desc_base).strip()

        for p in range(num_base + 1, tot_parc + 1):
            offset_meses = p - num_base
            m_calc = dt_base.month + offset_meses
            ano_p = dt_base.year + ((m_calc - 1) // 12)
            mes_p = ((m_calc - 1) % 12) + 1
            max_d = calendar.monthrange(ano_p, mes_p)[1]
            dia_p = min(dia_venc, max_d)
            dt_p = f"{ano_p:04d}-{mes_p:02d}-{dia_p:02d}"

            # Verifica se já existe a parcela p para esta série
            cur.execute("""
                SELECT COUNT(*) FROM transacoes
                WHERE (grupo_parcelamento = ? AND numero_parcela = ?)
                   OR (conta = ? AND numero_parcela = ? AND total_parcelas_compra = ? AND data LIKE ?)
            """, (grp, p, c["conta"], p, tot_parc, f"{ano_p}-{mes_p:02d}-%"))

            if cur.fetchone()[0] == 0:
                desc_p = f"{desc_base} - Parcela {p:02d}/{tot_parc:02d}"
                cur.execute("""
                    INSERT INTO transacoes (
                        data, descricao, valor, tipo, categoria, subcategoria,
                        conta, conta_id, pago, status_pagamento, afeta_saldo_bancario,
                        titular, numero_parcela, total_parcelas_compra, grupo_parcelamento
                    ) VALUES (?, ?, ?, 'despesa', ?, ?, ?, ?, 0, 'pendente', 0, ?, ?, ?, ?)
                """, (
                    dt_p, desc_p, float(c["valor"]), c["categoria"], c["subcategoria"] or "",
                    c["conta"], c["conta_id"], c["titular"] or "Carlos", p, tot_parc, grp
                ))
                inseridas += 1

    if inseridas > 0:
        conn.commit()
    return inseridas

# Teste com uma cópia em memória ou transação rollback
conn = sqlite3.connect("financas_remodelacao.db")
conn.row_factory = sqlite3.Row
try:
    qtd1 = materializar_parcelas_futuras_cartao(conn)
    print(f"Execução 1: {qtd1} parcelas geradas.")
    qtd2 = materializar_parcelas_futuras_cartao(conn)
    print(f"Execução 2 (Idempotência): {qtd2} parcelas geradas (esperado 0).")
    assert qtd2 == 0, f"Falha de idempotência: gerou {qtd2} na 2ª execução!"

    cur = conn.cursor()
    cur.execute("SELECT id, data, descricao, valor, titular, numero_parcela, total_parcelas_compra FROM transacoes WHERE data BETWEEN '2026-12-01' AND '2026-12-31' AND conta LIKE '%Inter Aparecida%'")
    rows_dez = cur.fetchall()
    print(f"\nParcelas de cartão em Dezembro/2026: {len(rows_dez)}")
    tot_dez = 0.0
    for r in rows_dez:
        print(dict(r))
        tot_dez += float(r["valor"])
    print(f"Total Fatura Dezembro/2026: R$ {tot_dez:.2f}")
    assert len(rows_dez) == 3, f"Esperado 3 parcelas em Dez/26, obtido {len(rows_dez)}"
    assert round(tot_dez, 2) == 1935.12, f"Total da fatura Dez/26 incorreto: {tot_dez}"
    print("Sucesso total no teste de materialização!")
finally:
    conn.close()

