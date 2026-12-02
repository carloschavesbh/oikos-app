with open("web_app.py", "r", encoding="utf-8") as f:
    code = f.read()

# 1. Dentro de coletar_dados_dashboard(), antes do return final
trecho_busca = '''    # 11. Resumo Anual e Despesas Eventuais
    try:
        import planejamento_anual_service
        cal_resumo = planejamento_anual_service.obter_calendario_anual(conn, ano_atual, mes_atual)
        proximas_despesas_resumo = [d for d in cal_resumo["todas_despesas"] if d["status"] != "paga"][:4]
        resumo_despesas_anuais = {
            "total_previsto": cal_resumo["total_geral_previsto"],
            "total_reservado": cal_resumo["total_geral_reservado"],
            "total_falta": cal_resumo["total_geral_falta"],
            "taxa_cobertura": cal_resumo["taxa_cobertura_global"],
            "proximas": proximas_despesas_resumo
        }
    except Exception:
        resumo_despesas_anuais = None'''

novos_calculos = '''    # 11. Resumo Anual e Despesas Eventuais
    try:
        import planejamento_anual_service
        cal_resumo = planejamento_anual_service.obter_calendario_anual(conn, ano_atual, mes_atual)
        proximas_despesas_resumo = [d for d in cal_resumo["todas_despesas"] if d["status"] != "paga"][:4]
        resumo_despesas_anuais = {
            "total_previsto": cal_resumo["total_geral_previsto"],
            "total_reservado": cal_resumo["total_geral_reservado"],
            "total_falta": cal_resumo["total_geral_falta"],
            "taxa_cobertura": cal_resumo["taxa_cobertura_global"],
            "proximas": proximas_despesas_resumo
        }
    except Exception:
        resumo_despesas_anuais = None

    # 12. Curva de Saldo (Histórico 7d + Projeção 7d)
    curva_saldo = calcular_curva_saldo_dashboard(conn, hoje)

    # 13. Gastos por Categoria (Rosca interativa Pagas vs Todas)
    gastos_categoria = calcular_gastos_categoria_rosca(conn, inicio_mes_str, fim_mes_str)

    # 14. Detalhamento e Segregação de Entradas Externas
    detalhes_entradas = calcular_detalhamento_entradas_dashboard(conn, inicio_mes_str, fim_mes_str)

    # 15. Resumo Consolidado Paga Leve
    try:
        cur.execute("""
            SELECT COALESCE(SUM(valor), 0), COUNT(*)
            FROM transacoes
            WHERE grupo_parcelamento IS NOT NULL AND (pago = 0 OR pago IS NULL) AND data >= ? AND data <= ?
        """, (inicio_mes_str, fim_mes_str))
        r_pl_mes = cur.fetchone()
        cur.execute("""
            SELECT COALESCE(SUM(valor), 0), COUNT(*)
            FROM transacoes
            WHERE grupo_parcelamento IS NOT NULL AND (pago = 0 OR pago IS NULL)
        """, ())
        r_pl_tot = cur.fetchone()
        pagaleve_resumo = {
            "mes_valor": float(r_pl_mes[0] or 0.0),
            "mes_qtd": int(r_pl_mes[1] or 0),
            "total_valor": float(r_pl_tot[0] or 0.0),
            "total_qtd": int(r_pl_tot[1] or 0),
            "limite_carlos": 300.0,
            "tem_compras": int(r_pl_tot[1] or 0) > 0
        }
    except Exception:
        pagaleve_resumo = {"mes_valor": 0.0, "mes_qtd": 0, "total_valor": 0.0, "total_qtd": 0, "limite_carlos": 300.0, "tem_compras": False}'''

if trecho_busca in code:
    code = code.replace(trecho_busca, novos_calculos, 1)
    print("Novos cálculos inseridos em coletar_dados_dashboard!")
else:
    print("trecho_busca não encontrado")

# 2. Atualizar o dict retornado por coletar_dados_dashboard
retorno_busca = '''        "resumo_patrimonio": resumo_patrimonio,
        "resumo_despesas_anuais": resumo_despesas_anuais
    }'''

retorno_subst = '''        "resumo_patrimonio": resumo_patrimonio,
        "resumo_despesas_anuais": resumo_despesas_anuais,
        "curva_saldo": curva_saldo,
        "gastos_categoria": gastos_categoria,
        "detalhes_entradas": detalhes_entradas,
        "pagaleve_resumo": pagaleve_resumo
    }'''

if retorno_busca in code:
    code = code.replace(retorno_busca, retorno_subst, 1)
    print("Chaves adicionadas ao retorno de coletar_dados_dashboard!")
else:
    print("retorno_busca não encontrado")

with open("web_app.py", "w", encoding="utf-8") as f:
    f.write(code)

