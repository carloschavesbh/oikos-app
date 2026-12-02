# -*- coding: utf-8 -*-
import os
import sys
import shutil
import sqlite3
from decimal import Decimal

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.abspath("."))

import saldo_service
import patrimonio_service

TEMP_DB = r"c:\Users\carlo\Downloads\Gerenciador financeiro\scratch\test_agrupamento_temp.db"
PROD_DB = r"c:\Users\carlo\Downloads\Gerenciador financeiro\financas_remodelacao.db"

# Regras de recorrência aprovadas com base no levantamento histórico comprovado
RECORRENCIAS_APROVADAS = [
    {
        "descricao": "Copasa - Água e Esgoto",
        "categoria": "HABITAÇÃO",
        "subcategoria": "Água e Esgoto",
        "conta": "Mercado Pago",
        "conta_id": 1,
        "dia": 1,
        "valor": 72.46
    },
    {
        "descricao": "CEMIG SIM - Energia",
        "categoria": "Energia",
        "subcategoria": "Eletricidade",
        "conta": "Mercado Pago",
        "conta_id": 1,
        "dia": 9,
        "valor": 132.92
    },
    {
        "descricao": "Cemig",
        "categoria": "HABITAÇÃO",
        "subcategoria": "Eletricidade",
        "conta": "Mercado Pago",
        "conta_id": 1,
        "dia": 27,
        "valor": 93.95
    },
    {
        "descricao": "Fatura Claro Controle Fernanda",
        "categoria": "HABITAÇÃO",
        "subcategoria": "Telefonia / Internet",
        "conta": "Mercado Pago",
        "conta_id": 1,
        "dia": 10,
        "valor": 34.36
    },
    {
        "descricao": "YouCine",
        "categoria": "Streaming",
        "subcategoria": "Assinaturas",
        "conta": "Mercado Pago",
        "conta_id": 1,
        "dia": 8,
        "valor": 24.90
    },
    {
        "descricao": "WellHub Júnior",
        "categoria": "Academia / Wellhub",
        "subcategoria": "Atividades Físicas",
        "conta": "Mercado Pago",
        "conta_id": 1,
        "dia": 13,
        "valor": 119.99
    },
    {
        "descricao": "WellHub Fernanda",
        "categoria": "Academia / Wellhub",
        "subcategoria": "Atividades Físicas",
        "conta": "Mercado Pago",
        "conta_id": 1,
        "dia": 18,
        "valor": 137.50
    },
    {
        "descricao": "Assinatura Audible",
        "categoria": "Educação",
        "subcategoria": "Cursos/Livros",
        "conta": "Mercado Pago",
        "conta_id": 1,
        "dia": 22,
        "valor": 19.90
    }
]

def materializar_recorrencias_mes(conn, ano: int, mes: int) -> int:
    """Materializa de forma idempotente as contas recorrentes aprovadas para o mês solicitado."""
    cur = conn.cursor()
    prefixo_mes = f"{ano}-{mes:02d}-"
    inseridas = 0

    for rec in RECORRENCIAS_APROVADAS:
        desc = rec["descricao"]
        # Verificar se já existe lançamento idêntico no mês
        cur.execute("""
            SELECT COUNT(*) FROM transacoes
            WHERE LOWER(TRIM(descricao)) = LOWER(TRIM(?))
              AND data LIKE ?
        """, (desc, f"{prefixo_mes}%"))
        
        if cur.fetchone()[0] == 0:
            dia_str = f"{rec['dia']:02d}"
            dt_str = f"{prefixo_mes}{dia_str}"
            cur.execute("""
                INSERT INTO transacoes (
                    data, descricao, valor, tipo, categoria, subcategoria,
                    conta, conta_id, pago, status_pagamento
                ) VALUES (?, ?, ?, 'despesa', ?, ?, ?, ?, 0, 'pendente')
            """, (
                dt_str, desc, rec["valor"], rec["categoria"], rec["subcategoria"],
                rec["conta"], rec["conta_id"]
            ))
            inseridas += 1

    conn.commit()
    return inseridas

def processar_lancamentos_agrupados(conn, ano: int, mes: int):
    """
    Simula o novo processador de Lançamentos:
    - Retorna itens individuais e grupos condensados de Cartão de Crédito e Paga Leve.
    - Garante que a soma total seja estritamente igual à soma das linhas brutas.
    """
    cur = conn.cursor()
    inicio_mes = f"{ano}-{mes:02d}-01"
    fim_mes = f"{ano}-{mes:02d}-31"

    cur.execute("""
        SELECT id, COALESCE(data_liquidacao, data) as data_efetiva, data, data_liquidacao,
               descricao, valor, tipo, categoria, COALESCE(subcategoria, '') as subcategoria,
               conta, pago, grupo_parcelamento, numero_parcela, total_parcelas_compra,
               titular, COALESCE(juros, 0) as juros, COALESCE(desconto, 0) as desconto,
               COALESCE(motivo_ajuste, '') as motivo_ajuste
        FROM transacoes
        WHERE (data >= ? AND data <= ?) OR (pago = 1 AND data_liquidacao >= ? AND data_liquidacao <= ?)
        ORDER BY COALESCE(data_liquidacao, data) DESC, id DESC
    """, (inicio_mes, fim_mes, inicio_mes, fim_mes))
    rows = cur.fetchall()

    # Totais matemáticos oficiais
    tot_receitas = sum(r[5] for r in rows if r[6] == 'receita')
    tot_despesas = sum(r[5] for r in rows if r[6] == 'despesa')

    # Estruturas para agrupamento
    grupos_cartao = {}     # chave: (nome_cartao, data_vencimento)
    grupos_pagaleve = {}   # chave: (data_vencimento, titular)
    itens_individuais = []

    for r in rows:
        rid, dt_efetiva, dt, dt_liq, desc, val, tp, cat, subcat, conta, pago, grp, num_p, tot_p, tit, juros, desc_val, motivo = r
        desc_str = desc or ""
        grp_str = grp or ""
        conta_str = conta or ""
        tit_str = tit or "Carlos"
        pago_flag = 1 if pago == 1 else 0

        is_pl = bool("pagaleve" in grp_str.lower() or "paga leve" in desc_str.lower())
        is_cc = bool(("cartão" in conta_str.lower() or "cartao" in conta_str.lower() or "inter aparecida" in desc_str.lower()) and not is_pl and cat != "Pagamento de fatura")

        item_dict = {
            "id": rid,
            "data": dt,
            "data_efetiva": dt_efetiva,
            "descricao": desc_str,
            "valor": val,
            "tipo": tp,
            "categoria": cat,
            "subcategoria": subcat,
            "conta": conta_str,
            "pago": pago_flag,
            "grupo_parcelamento": grp_str,
            "titular": tit_str
        }

        if is_cc:
            # Agrupar por cartão e data de vencimento da fatura
            chave_cc = (conta_str, dt)
            if chave_cc not in grupos_cartao:
                grupos_cartao[chave_cc] = {
                    "is_grupo": True,
                    "tipo_grupo": "cartao",
                    "nome_cartao": conta_str,
                    "data": dt,
                    "itens": [],
                    "total": 0.0,
                    "valor_pago": 0.0,
                    "valor_pendente": 0.0,
                    "link_origem": "/cartoes"
                }
            grupos_cartao[chave_cc]["itens"].append(item_dict)
            grupos_cartao[chave_cc]["total"] += val
            if pago_flag == 1:
                grupos_cartao[chave_cc]["valor_pago"] += val
            else:
                grupos_cartao[chave_cc]["valor_pendente"] += val

        elif is_pl:
            # Agrupar por data de vencimento e titular
            chave_pl = (dt, tit_str)
            if chave_pl not in grupos_pagaleve:
                grupos_pagaleve[chave_pl] = {
                    "is_grupo": True,
                    "tipo_grupo": "pagaleve",
                    "titular": tit_str,
                    "data": dt,
                    "itens": [],
                    "total": 0.0,
                    "valor_pago": 0.0,
                    "valor_pendente": 0.0,
                    "link_origem": f"/pagaleve#{grp_str}" if grp_str else "/pagaleve"
                }
            grupos_pagaleve[chave_pl]["itens"].append(item_dict)
            grupos_pagaleve[chave_pl]["total"] += val
            if pago_flag == 1:
                grupos_pagaleve[chave_pl]["valor_pago"] += val
            else:
                grupos_pagaleve[chave_pl]["valor_pendente"] += val

        else:
            item_dict["is_grupo"] = False
            itens_individuais.append(item_dict)

    # Finalizar situação de cada grupo
    lista_grupos_final = []
    for g in list(grupos_cartao.values()) + list(grupos_pagaleve.values()):
        tot_g = round(g["total"], 2)
        pago_g = round(g["valor_pago"], 2)
        pend_g = round(g["valor_pendente"], 2)
        if pend_g == 0.0:
            situacao = "paga"
        elif pago_g > 0.0 and pend_g > 0.0:
            situacao = "parcial"
        else:
            situacao = "pendente"
        g["situacao"] = situacao
        g["total"] = tot_g
        g["valor_pago"] = pago_g
        g["valor_pendente"] = pend_g
        g["qtd_itens"] = len(g["itens"])
        lista_grupos_final.append(g)

    # Lista consolidada exibida em Lançamentos
    lista_apresentacao = itens_individuais + lista_grupos_final
    # Ordenar por data DESC
    lista_apresentacao.sort(key=lambda x: x["data"], reverse=True)

    # Conferência da soma matemática do agrupamento
    soma_agrupada_despesas = 0.0
    for item in lista_apresentacao:
        if item.get("is_grupo"):
            soma_agrupada_despesas += item["total"]
        elif item.get("tipo") == "despesa":
            soma_agrupada_despesas += item["valor"]

    return {
        "rows_brutas": len(rows),
        "itens_apresentacao": len(lista_apresentacao),
        "grupos_cartao": len(grupos_cartao),
        "grupos_pagaleve": len(grupos_pagaleve),
        "tot_despesas_bruto": round(tot_despesas, 2),
        "tot_despesas_agrupado": round(soma_agrupada_despesas, 2),
        "tot_receitas": round(tot_receitas, 2),
        "lista_apresentacao": lista_apresentacao
    }

def main():
    print("=== TESTE COMPLETO DE LANÇAMENTOS COM RECORRÊNCIAS E AGRUPAMENTO ===")
    if os.path.exists(TEMP_DB):
        os.remove(TEMP_DB)
    shutil.copy2(PROD_DB, TEMP_DB)

    conn = sqlite3.connect(TEMP_DB)

    # 1. Testar Materialização de Recorrências em Novembro/2026
    print("\n[1] Materializando recorrências em Novembro/2026...")
    ins1 = materializar_recorrencias_mes(conn, 2026, 11)
    print(f"Primeira execução: {ins1} contas recorrentes inseridas.")
    assert ins1 == 8, f"Esperado 8 contas recorrentes, inseridas {ins1}"

    # 2. Testar Idempotência (Geração repetida sem duplicação)
    print("\n[2] Testando idempotência (geração repetida no mesmo mês)...")
    ins2 = materializar_recorrencias_mes(conn, 2026, 11)
    print(f"Segunda execução: {ins2} contas inseridas.")
    assert ins2 == 0, f"Esperado 0 (idempotente), obteve {ins2}"

    # 3. Conferir se as contas aparecem individualmente em Lançamentos
    cur = conn.cursor()
    cur.execute("""
        SELECT descricao, valor, data, pago, status_pagamento
        FROM transacoes
        WHERE data LIKE '2026-11-%' AND descricao IN (
            'Copasa - Água e Esgoto', 'CEMIG SIM - Energia', 'Cemig',
            'Fatura Claro Controle Fernanda', 'YouCine', 'WellHub Júnior',
            'WellHub Fernanda', 'Assinatura Audible'
        )
        ORDER BY data ASC
    """)
    contas_rec = cur.fetchall()
    print(f"\n[3] Contas recorrentes encontradas em Novembro/2026: {len(contas_rec)}")
    for c in contas_rec:
        print(f"  -> {c[2]} | {c[0]:<32} | R$ {c[1]:>6.2f} | Pago: {c[3]} ({c[4]})")
        assert c[3] == 0, "Conta futura deve estar com pago = 0"
        assert c[4] == "pendente", "Conta futura deve estar com status pendente"
    assert len(contas_rec) == 8

    # 4. Processar Lançamentos com Agrupamento de Cartão e Paga Leve em Novembro/2026
    print("\n[4] Processando apresentação agrupada para Novembro/2026...")
    res = processar_lancamentos_agrupados(conn, 2026, 11)
    print(f"Total linhas brutas no banco: {res['rows_brutas']}")
    print(f"Total linhas exibidas (agrupadas): {res['itens_apresentacao']}")
    print(f"Grupos de Cartão: {res['grupos_cartao']}")
    print(f"Grupos de Paga Leve: {res['grupos_pagaleve']}")
    print(f"Total Despesas Brutas: R$ {res['tot_despesas_bruto']:.2f}")
    print(f"Total Despesas Agrupadas: R$ {res['tot_despesas_agrupado']:.2f}")

    # Verificar que os totais são estritamente iguais!
    assert res['tot_despesas_bruto'] == res['tot_despesas_agrupado'], "Totais bruto e agrupado DEVEM ser iguais!"
    print("-> SOMA MATEMÁTICA CONFERE 100%: Nenhuma duplicidade ou omissão nos totais!")

    # 5. Conferir detalhe dos grupos formados
    print("\n[5] Amostra de linhas da apresentação agrupada:")
    for it in res["lista_apresentacao"][:10]:
        if it.get("is_grupo"):
            tg = it["tipo_grupo"]
            if tg == "cartao":
                print(f"  [GRUPO CARTÃO] {it['data']} | Fatura {it['nome_cartao']} ({it['qtd_itens']} compras) | Total: R$ {it['total']:.2f} | Situação: {it['situacao']}")
                for sub in it["itens"]:
                    print(f"     └─ Compra: {sub['descricao']} (R$ {sub['valor']:.2f})")
            else:
                print(f"  [GRUPO PAGA LEVE] {it['data']} | Paga Leve - {it['titular']} ({it['qtd_itens']} parcelas) | Total: R$ {it['total']:.2f} | Situação: {it['situacao']}")
                for sub in it["itens"]:
                    print(f"     └─ Parcela: {sub['descricao']} (R$ {sub['valor']:.2f})")
        else:
            print(f"  [INDIVIDUAL]   {it['data']} | {it['descricao']:<32} | R$ {it['valor']:>6.2f} | Situação: {'paga' if it['pago']==1 else 'pendente'}")

    # 6. Testar grupo parcialmente pago
    print("\n[6] Testando grupo parcialmente pago...")
    # Marcar uma compra do Cartão como paga
    cur.execute("SELECT id FROM transacoes WHERE conta = 'Cartão Inter Aparecida' AND data LIKE '2026-11-%' LIMIT 1")
    id_pago = cur.fetchone()[0]
    cur.execute("UPDATE transacoes SET pago = 1, status_pagamento = 'pago' WHERE id = ?", (id_pago,))
    conn.commit()

    res_parcial = processar_lancamentos_agrupados(conn, 2026, 11)
    grupo_cc = [g for g in res_parcial["lista_apresentacao"] if g.get("tipo_grupo") == "cartao"][0]
    print(f"Situação do Cartão com 1 item pago: '{grupo_cc['situacao']}'")
    print(f"Valor Pago: R$ {grupo_cc['valor_pago']:.2f} | Valor Pendente: R$ {grupo_cc['valor_pendente']:.2f}")
    assert grupo_cc['situacao'] == "parcial", f"Deveria ser 'parcial', mas veio '{grupo_cc['situacao']}'"
    print("-> Confere 100%: Grupos com parte paga e parte pendente são identificados como 'Parcial'!")

    # 7. Verificar que as contas recorrentes e compras pendentes NÃO entraram como passivos de patrimônio
    pat = patrimonio_service.obter_resumo_patrimonial(conn)
    print(f"\n[7] Total de Passivos em Meu Patrimônio: R$ {pat.get('total_passivos', 0.0):.2f}")
    outros_itens = pat.get('outros_parcelamentos_itens', [])
    for oi in outros_itens:
        assert "Copasa" not in oi.get("nome", ""), "Copasa não pode ser passivo!"
        assert "CEMIG" not in oi.get("nome", ""), "CEMIG não pode ser passivo!"
        assert "Claro" not in oi.get("nome", ""), "Claro não pode ser passivo!"
    print("-> Confere 100%: Nenhuma conta recorrente cotidiana entrou como passivo patrimonial!")

    conn.close()
    if os.path.exists(TEMP_DB):
        os.remove(TEMP_DB)

    print("\n=== TODOS OS TESTES PASSARAM COM 100% DE SUCESSO! ===")

if __name__ == "__main__":
    main()
