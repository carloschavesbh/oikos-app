# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
conn.row_factory = sqlite3.Row
cur = conn.cursor()

# 1. Cartões de Crédito cadastrados
cur.execute("SELECT id, nome FROM cartoes")
cartoes_nomes = [r["nome"] for r in cur.fetchall()]

ids_processados = set()
transacoes_cartao = []
total_cartao = 0.0

if cartoes_nomes:
    placeholders = ",".join("?" for _ in cartoes_nomes)
    cur.execute(f"""
        SELECT id, descricao, valor, data, conta, categoria
        FROM transacoes
        WHERE conta IN ({placeholders}) AND (pago = 0 OR pago IS NULL)
        ORDER BY data ASC
    """, cartoes_nomes)
    for r in cur.fetchall():
        ids_processados.add(r["id"])
        val = float(r["valor"] or 0.0)
        total_cartao += val
        transacoes_cartao.append({
            "id": r["id"],
            "descricao": r["descricao"],
            "valor": val,
            "data": str(r["data"]),
            "cartao": r["conta"]
        })

# 2. Obrigações do Paga Leve
transacoes_pagaleve = []
total_pagaleve = 0.0
cur.execute("""
    SELECT id, descricao, valor, data, grupo_parcelamento, categoria
    FROM transacoes
    WHERE grupo_parcelamento LIKE 'pagaleve_%' AND (pago = 0 OR pago IS NULL)
    ORDER BY data ASC
""")
for r in cur.fetchall():
    if r["id"] not in ids_processados:
        ids_processados.add(r["id"])
        val = float(r["valor"] or 0.0)
        total_pagaleve += val
        transacoes_pagaleve.append({
            "id": r["id"],
            "descricao": r["descricao"],
            "valor": val,
            "data": str(r["data"]),
            "grupo": r["grupo_parcelamento"]
        })

# 3. Dívidas & Acordos Formais cadastrados (dividas_gerenciamento)
cur.execute("""
    SELECT id, credor, descricao, saldo_atual, valor_original, bem_id, status
    FROM dividas_gerenciamento
    WHERE status = 'ativa'
""")
dividas_formais = []
total_dividas_formais = 0.0
for rd in cur.fetchall():
    s_atual = float(rd["saldo_atual"] or 0.0)
    total_dividas_formais += s_atual
    dividas_formais.append({
        "id": rd["id"],
        "credor": rd["credor"],
        "descricao": rd["descricao"],
        "saldo_atual": s_atual,
        "valor_original": float(rd["valor_original"] or 0.0),
        "bem_id": rd["bem_id"]
    })

# 4. Outros Parcelamentos Legítimos de compras financiadas / crediários fora de cartão e fora de Paga Leve
# Regra do Oikos: Contas orçamentárias cotidianas (luz, água, telefonia, internet, assinaturas, mensalidades),
# mesmo quando pendentes, atrasadas ou repetidas em meses futuros, pertencem ao orçamento e contas a pagar.
# Não devem ser convertidas em passivos patrimoniais.
transacoes_outros_parc = []
total_outros_parc = 0.0

cur.execute("""
    SELECT id, descricao, valor, data, categoria, subcategoria, conta, grupo_parcelamento, numero_parcela, total_parcelas_compra
    FROM transacoes
    WHERE grupo_parcelamento IS NOT NULL
      AND grupo_parcelamento != ''
      AND NOT grupo_parcelamento LIKE 'pagaleve_%'
      AND NOT grupo_parcelamento LIKE 'fixa_%'
      AND NOT grupo_parcelamento LIKE 'recorren%'
      AND (pago = 0 OR pago IS NULL)
      AND tipo = 'despesa'
    ORDER BY data ASC
""")
candidatas_outros = cur.fetchall()
for r in candidatas_outros:
    if r["id"] not in ids_processados:
        # Se for compra parcelada legítima de bem durável
        cat = str(r["categoria"] or "").strip().lower()
        if cat not in ("moradia/contas", "habitação", "habitacao", "telefonia", "energia", "água"):
            ids_processados.add(r["id"])
            val = float(r["valor"] or 0.0)
            total_outros_parc += val
            transacoes_outros_parc.append({
                "id": r["id"],
                "descricao": r["descricao"],
                "valor": val,
                "data": str(r["data"]),
                "grupo": r["grupo_parcelamento"]
            })

total_passivos = round(total_dividas_formais + total_cartao + total_pagaleve + total_outros_parc, 2)

print("=" * 60)
print(f"Cartões: {len(transacoes_cartao)} itens -> R$ {total_cartao:.2f}")
print(f"Paga Leve: {len(transacoes_pagaleve)} parcelas -> R$ {total_pagaleve:.2f}")
print(f"Dívidas Formais: {len(dividas_formais)} cadastradas -> R$ {total_dividas_formais:.2f}")
print(f"Outros Parcelamentos Legítimos: {len(transacoes_outros_parc)} -> R$ {total_outros_parc:.2f}")
print(f"TOTAL PASSIVOS CONSOLIDADO: R$ {total_passivos:.2f}")
print("=" * 60)

conn.close()
