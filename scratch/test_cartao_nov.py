import sys, os
sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.getcwd())

import web_app

# Let's inspect cartao_ativo returned by pagina_cartoes for nov/2026:
conn = web_app.conectar_db()
cur = conn.cursor()
cur.execute("""
    SELECT id, data, descricao, valor, categoria, conta, pago,
           grupo_parcelamento, numero_parcela, total_parcelas_compra, titular, COALESCE(juros, 0) as juros, ref_externa
    FROM transacoes
    WHERE tipo = 'despesa'
      AND strftime('%Y-%m', data) = '2026-11'
      AND (conta = 'Cartão Inter Aparecida' OR conta_id = 40 OR conta = 'Cartão Inter Aparecida' OR descricao LIKE '%Inter Aparecida%')
      AND COALESCE(categoria, '') != 'Pagamento de fatura'
      AND descricao NOT LIKE 'Pagamento de fatura%'
      AND (grupo_parcelamento IS NULL OR grupo_parcelamento NOT LIKE 'pagaleve%')
    ORDER BY data ASC, id ASC
""")
items = cur.fetchall()
print(f"Total items found for Cartao Inter Aparecida 2026-11: {len(items)}")
tot = 0.0
for it in items:
    print(f"  {it['id']} | {it['data']} | {it['descricao']} | R$ {it['valor']:.2f} | pago={it['pago']} | ref={it['ref_externa']}")
    tot += float(it['valor'] or 0.0)
print(f"Total: R$ {tot:.2f}")
conn.close()

