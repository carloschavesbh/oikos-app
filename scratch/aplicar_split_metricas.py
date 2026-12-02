# -*- coding: utf-8 -*-
"""
Script de atualização segura do backend web_app.py para suporte a split de pagamentos
em Abastecimentos (Drive) e Lançamentos Financeiros.
"""
import re

with open("web_app.py", "r", encoding="utf-8") as f:
    conteudo = f.read()

# ---------------------------------------------------------------------------
# 1. ATUALIZAR calcular_metricas_drive_consolidado
# ---------------------------------------------------------------------------
alvo_metricas_antigo = """    cur.execute(\"\"\"
        SELECT id, data, valor_bruto, desconto, valor_pago, litros, combustivel,
               preco_litro, posto, hodometro, observacao, COALESCE(app_desconto, '') as app_desconto,
               COALESCE(conta, 'Dinheiro / Carteira') as conta, transacao_id
        FROM veiculo_abastecimentos
        ORDER BY data DESC, id DESC
    \"\"\")
    abasts_raw = cur.fetchall()
    abastecimentos = []
    for a in abasts_raw:
        dt_str = str(a["data"])[:10]
        try:
            dt_fmt = datetime.datetime.strptime(dt_str, "%Y-%m-%d").strftime("%d/%m")
        except Exception:
            dt_fmt = dt_str

        val_pago = round(float(a["valor_pago"] or 0.0), 2)
        val_bomba = round(float(a["valor_bruto"] or val_pago), 2)
        economia = round(max(0.0, val_bomba - val_pago), 2) if val_bomba > val_pago else round(float(a["desconto"] or 0.0), 2)
        if val_bomba < val_pago + economia:
            val_bomba = round(val_pago + economia, 2)

        pct_economia = round((economia / val_bomba) * 100.0, 1) if (val_bomba > 0 and economia > 0) else 0.0
        lits = round(float(a["litros"] or 0.0), 3)
        preco_real_litro = round(val_pago / lits, 3) if lits > 0 else float(a["preco_litro"] or 0.0)
        preco_bomba_litro = round(val_bomba / lits, 3) if lits > 0 else preco_real_litro

        app_raw = (a["app_desconto"] or "").strip()
        obs_str = a["observacao"] or ""
        if not app_raw or app_raw == "Nenhum":
            if economia > 0:
                obs_low = obs_str.lower()
                if "99" in obs_low:
                    app_nome = "99 Abastece"
                elif "shell" in obs_low:
                    app_nome = "Shell Box"
                elif "soutag" in obs_low:
                    app_nome = "SouTag"
                elif "premmia" in obs_low:
                    app_nome = "Premmia"
                else:
                    app_nome = "Posto / Outro"
            else:
                app_nome = "Nenhum"
        else:
            app_nome = app_raw

        economia_badge = f"Economia de {formatar_moeda_br(economia)} ({pct_economia:.1f}%) via {app_nome}" if economia > 0 else ""

        abastecimentos.append({
            "id": a["id"],
            "data": dt_str,
            "data_formatada": dt_fmt,
            "valor_bomba": val_bomba,
            "valor_pago": val_pago,
            "economia": economia,
            "pct_economia": pct_economia,
            "app_desconto": app_nome,
            "economia_badge": economia_badge,
            "litros": lits,
            "combustivel": a["combustivel"] or "Etanol",
            "preco_litro": preco_real_litro,
            "preco_bomba_litro": preco_bomba_litro,
            "posto": a["posto"] or "Posto de Combustível",
            "conta": a["conta"] or "Dinheiro / Carteira",
            "hodometro": float(a["hodometro"] or 0.0),
            "observacao": obs_str,
            "transacao_id": a["transacao_id"]
        })"""

alvo_metricas_novo = """    cur.execute(\"\"\"
        SELECT id, data, valor_bruto, desconto, valor_pago, litros, combustivel,
               preco_litro, posto, hodometro, observacao, COALESCE(app_desconto, '') as app_desconto,
               COALESCE(conta, 'Dinheiro / Carteira') as conta, transacao_id,
               COALESCE(split_pagamento, 0) as split_pagamento,
               conta_2, conta_2_id, valor_pago_1, valor_pago_2, transacao_2_id
        FROM veiculo_abastecimentos
        ORDER BY data DESC, id DESC
    \"\"\")
    abasts_raw = cur.fetchall()
    abastecimentos = []
    for a in abasts_raw:
        dt_str = str(a["data"])[:10]
        try:
            dt_fmt = datetime.datetime.strptime(dt_str, "%Y-%m-%d").strftime("%d/%m")
        except Exception:
            dt_fmt = dt_str

        val_pago = round(float(a["valor_pago"] or 0.0), 2)
        val_bomba = round(float(a["valor_bruto"] or val_pago), 2)
        economia = round(max(0.0, val_bomba - val_pago), 2) if val_bomba > val_pago else round(float(a["desconto"] or 0.0), 2)
        if val_bomba < val_pago + economia:
            val_bomba = round(val_pago + economia, 2)

        pct_economia = round((economia / val_bomba) * 100.0, 1) if (val_bomba > 0 and economia > 0) else 0.0
        lits = round(float(a["litros"] or 0.0), 3)
        preco_real_litro = round(val_pago / lits, 3) if lits > 0 else float(a["preco_litro"] or 0.0)
        preco_bomba_litro = round(val_bomba / lits, 3) if lits > 0 else preco_real_litro

        app_raw = (a["app_desconto"] or "").strip()
        obs_str = a["observacao"] or ""
        if not app_raw or app_raw == "Nenhum":
            if economia > 0:
                obs_low = obs_str.lower()
                if "99" in obs_low:
                    app_nome = "99 Abastece"
                elif "shell" in obs_low:
                    app_nome = "Shell Box"
                elif "soutag" in obs_low:
                    app_nome = "SouTag"
                elif "premmia" in obs_low:
                    app_nome = "Premmia"
                else:
                    app_nome = "Posto / Outro"
            else:
                app_nome = "Nenhum"
        else:
            app_nome = app_raw

        economia_badge = f"Economia de {formatar_moeda_br(economia)} ({pct_economia:.1f}%) via {app_nome}" if economia > 0 else ""

        eh_split = int(a["split_pagamento"] or 0) == 1
        c2_str = str(a["conta_2"] or "").strip()
        val_1 = round(float(a["valor_pago_1"] if a["valor_pago_1"] is not None else val_pago), 2)
        val_2 = round(float(a["valor_pago_2"] or 0.0), 2)
        if eh_split and c2_str:
            conta_label = f"{a['conta']} ({formatar_moeda_br(val_1)}) + {c2_str} ({formatar_moeda_br(val_2)})"
        else:
            conta_label = a["conta"] or "Dinheiro / Carteira"

        abastecimentos.append({
            "id": a["id"],
            "data": dt_str,
            "data_formatada": dt_fmt,
            "valor_bomba": val_bomba,
            "valor_pago": val_pago,
            "economia": economia,
            "pct_economia": pct_economia,
            "app_desconto": app_nome,
            "economia_badge": economia_badge,
            "litros": lits,
            "combustivel": a["combustivel"] or "Etanol",
            "preco_litro": preco_real_litro,
            "preco_bomba_litro": preco_bomba_litro,
            "posto": a["posto"] or "Posto de Combustível",
            "conta": a["conta"] or "Dinheiro / Carteira",
            "conta_label": conta_label,
            "split_pagamento": 1 if eh_split else 0,
            "conta_2": c2_str,
            "conta_2_id": a["conta_2_id"],
            "valor_pago_1": val_1,
            "valor_pago_2": val_2,
            "transacao_2_id": a["transacao_2_id"],
            "hodometro": float(a["hodometro"] or 0.0),
            "observacao": obs_str,
            "transacao_id": a["transacao_id"]
        })"""

# Normaliza \r\n para \n para substituição segura
conteudo_norm = conteudo.replace("\r\n", "\n")
if alvo_metricas_antigo in conteudo_norm:
    conteudo_norm = conteudo_norm.replace(alvo_metricas_antigo, alvo_metricas_novo, 1)
    print("calcular_metricas_drive_consolidado atualizado com sucesso!")
else:
    print("ERRO: Bloco calcular_metricas_drive_consolidado não encontrado exatamente.")

with open("web_app.py", "w", encoding="utf-8") as f:
    f.write(conteudo_norm.replace("\n", "\r\n"))

