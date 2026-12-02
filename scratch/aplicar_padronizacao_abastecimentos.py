# -*- coding: utf-8 -*-
"""
Aplica:
1. Ajustes nas rotas de criação/edição/listagem em web_app.py:
   - Descrição concisa 'Abastecimento - {comb_nome}'
   - Categoria 'Veículo (Trabalho)' e Subcategoria 'Combustível'
   - Sem economia_badge na tabela geral de lançamentos
2. Ajustes na tabela templates/lancamentos.html:
   - Oculta badges de telemetria e desconto em abastecimentos
   - Exibe Categoria Pai e '↳ Subcategoria' consistente
"""

# =========================================================================
# 1. web_app.py
# =========================================================================
with open('web_app.py', 'r', encoding='utf-8') as f:
    web_content = f.read()

# 1.1 Listagem de Lançamentos: não injetar economia_badge na tabela geral
alvo_badge = '            "economia_badge": abast_map.get(r["id"], ""),'
rep_badge = '            "economia_badge": "",'
assert alvo_badge in web_content, "alvo_badge não encontrado em web_app.py"
web_content = web_content.replace(alvo_badge, rep_badge)

# 1.2 Rota de Criação de Abastecimentos (api_drive_abastecimento_criar)
alvo_criar_split = """            # 1. Registrar 2 movimentações de saída vinculadas
            desc_trans_1 = f"Abastecimento {comb_nome} ({lits:.2f}L) - {posto_nome} (1/2 via {cnome_1})"
            cur.execute(\"\"\"
                INSERT INTO transacoes (data, descricao, valor, tipo, categoria, conta, conta_id, pago, afeta_saldo_bancario, desconto, motivo_ajuste, status_rateio)
                VALUES (?, ?, ?, 'despesa', 'Combustível (Trabalho)', ?, ?, 1, 1, ?, ?, 'split_1')
            \"\"\", (data_iso, desc_trans_1, v1, cnome_1, cid_1, desc_val, motivo_desc))
            trans_id = cur.lastrowid

            desc_trans_2 = f"Abastecimento {comb_nome} ({lits:.2f}L) - {posto_nome} (2/2 via {cnome_2})"
            cur.execute(\"\"\"
                INSERT INTO transacoes (data, descricao, valor, tipo, categoria, conta, conta_id, pago, afeta_saldo_bancario, desconto, motivo_ajuste, status_rateio)
                VALUES (?, ?, ?, 'despesa', 'Combustível (Trabalho)', ?, ?, 1, 1, 0, ?, 'split_2')
            \"\"\", (data_iso, desc_trans_2, v2, cnome_2, cid_2, motivo_desc))"""

rep_criar_split = """            # 1. Registrar 2 movimentações de saída vinculadas
            desc_trans_1 = f"Abastecimento - {comb_nome} (1/2 via {cnome_1})"
            cur.execute(\"\"\"
                INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, desconto, motivo_ajuste, status_rateio)
                VALUES (?, ?, ?, 'despesa', 'Veículo (Trabalho)', 'Combustível', ?, ?, 1, 1, ?, ?, 'split_1')
            \"\"\", (data_iso, desc_trans_1, v1, cnome_1, cid_1, desc_val, motivo_desc))
            trans_id = cur.lastrowid

            desc_trans_2 = f"Abastecimento - {comb_nome} (2/2 via {cnome_2})"
            cur.execute(\"\"\"
                INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, desconto, motivo_ajuste, status_rateio)
                VALUES (?, ?, ?, 'despesa', 'Veículo (Trabalho)', 'Combustível', ?, ?, 1, 1, 0, ?, 'split_2')
            \"\"\", (data_iso, desc_trans_2, v2, cnome_2, cid_2, motivo_desc))"""

assert alvo_criar_split in web_content, "alvo_criar_split não encontrado em web_app.py"
web_content = web_content.replace(alvo_criar_split, rep_criar_split)

alvo_criar_simples = """            cid_1, cnome_1 = resolver_conta_bancaria(conn, conta_nome)
            desc_trans = f"Abastecimento {comb_nome} ({lits:.2f}L) - {posto_nome}"
            cur.execute(\"\"\"
                INSERT INTO transacoes (data, descricao, valor, tipo, categoria, conta, conta_id, pago, afeta_saldo_bancario, desconto, motivo_ajuste)
                VALUES (?, ?, ?, 'despesa', 'Combustível (Trabalho)', ?, ?, 1, 1, ?, ?)
            \"\"\", (data_iso, desc_trans, val_pago, cnome_1, cid_1, desc_val, motivo_desc))"""

rep_criar_simples = """            cid_1, cnome_1 = resolver_conta_bancaria(conn, conta_nome)
            desc_trans = f"Abastecimento - {comb_nome}"
            cur.execute(\"\"\"
                INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, desconto, motivo_ajuste)
                VALUES (?, ?, ?, 'despesa', 'Veículo (Trabalho)', 'Combustível', ?, ?, 1, 1, ?, ?)
            \"\"\", (data_iso, desc_trans, val_pago, cnome_1, cid_1, desc_val, motivo_desc))"""

assert alvo_criar_simples in web_content, "alvo_criar_simples não encontrado em web_app.py"
web_content = web_content.replace(alvo_criar_simples, rep_criar_simples)

# 1.3 Rota de Edição de Abastecimentos (api_drive_abastecimento_editar)
alvo_editar = """        desc_trans_1 = f"Abastecimento {comb_nome} ({lits:.2f}L) - {posto_nome}" + (f" (1/2 via {conta_nome})" if eh_split else "")
        val_tr_1 = val_pago_1 if eh_split else val_pago

        if trans_id:
            cur.execute(\"\"\"
                UPDATE transacoes
                SET data = ?, descricao = ?, valor = ?, conta = ?, conta_id = ?,
                    desconto = ?, motivo_ajuste = ?, status_rateio = ?
                WHERE id = ?
            \"\"\", (data_raw, desc_trans_1, val_tr_1, conta_nome, conta_id, desc_val, motivo_desc, ('split_1' if eh_split else None), trans_id))
        else:
            cur.execute(\"\"\"
                INSERT INTO transacoes (data, descricao, valor, tipo, categoria, conta, conta_id, pago, afeta_saldo_bancario, desconto, motivo_ajuste, status_rateio)
                VALUES (?, ?, ?, 'despesa', 'Combustível (Trabalho)', ?, ?, 1, 1, ?, ?, ?)
            \"\"\", (data_raw, desc_trans_1, val_tr_1, conta_nome, conta_id, desc_val, motivo_desc, ('split_1' if eh_split else None)))
            trans_id = cur.lastrowid

        # Sincronização da Transação 2
        if eh_split:
            desc_trans_2 = f"Abastecimento {comb_nome} ({lits:.2f}L) - {posto_nome} (2/2 via {c2_nome})"
            if trans_2_id:
                cur.execute(\"\"\"
                    UPDATE transacoes
                    SET data = ?, descricao = ?, valor = ?, conta = ?, conta_id = ?,
                        desconto = 0, motivo_ajuste = ?, status_rateio = 'split_2'
                    WHERE id = ?
                \"\"\", (data_raw, desc_trans_2, val_pago_2, c2_nome, c2_id, motivo_desc, trans_2_id))
            else:
                cur.execute(\"\"\"
                    INSERT INTO transacoes (data, descricao, valor, tipo, categoria, conta, conta_id, pago, afeta_saldo_bancario, desconto, motivo_ajuste, status_rateio)
                    VALUES (?, ?, ?, 'despesa', 'Combustível (Trabalho)', ?, ?, 1, 1, 0, ?, 'split_2')
                \"\"\", (data_raw, desc_trans_2, val_pago_2, c2_nome, c2_id, motivo_desc))"""

rep_editar = """        desc_trans_1 = f"Abastecimento - {comb_nome}" + (f" (1/2 via {conta_nome})" if eh_split else "")
        val_tr_1 = val_pago_1 if eh_split else val_pago

        if trans_id:
            cur.execute(\"\"\"
                UPDATE transacoes
                SET data = ?, descricao = ?, valor = ?, categoria = 'Veículo (Trabalho)', subcategoria = 'Combustível',
                    conta = ?, conta_id = ?, desconto = ?, motivo_ajuste = ?, status_rateio = ?
                WHERE id = ?
            \"\"\", (data_raw, desc_trans_1, val_tr_1, conta_nome, conta_id, desc_val, motivo_desc, ('split_1' if eh_split else None), trans_id))
        else:
            cur.execute(\"\"\"
                INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, desconto, motivo_ajuste, status_rateio)
                VALUES (?, ?, ?, 'despesa', 'Veículo (Trabalho)', 'Combustível', ?, ?, 1, 1, ?, ?, ?)
            \"\"\", (data_raw, desc_trans_1, val_tr_1, conta_nome, conta_id, desc_val, motivo_desc, ('split_1' if eh_split else None)))
            trans_id = cur.lastrowid

        # Sincronização da Transação 2
        if eh_split:
            desc_trans_2 = f"Abastecimento - {comb_nome} (2/2 via {c2_nome})"
            if trans_2_id:
                cur.execute(\"\"\"
                    UPDATE transacoes
                    SET data = ?, descricao = ?, valor = ?, categoria = 'Veículo (Trabalho)', subcategoria = 'Combustível',
                        conta = ?, conta_id = ?, desconto = 0, motivo_ajuste = ?, status_rateio = 'split_2'
                    WHERE id = ?
                \"\"\", (data_raw, desc_trans_2, val_pago_2, c2_nome, c2_id, motivo_desc, trans_2_id))
            else:
                cur.execute(\"\"\"
                    INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, desconto, motivo_ajuste, status_rateio)
                    VALUES (?, ?, ?, 'despesa', 'Veículo (Trabalho)', 'Combustível', ?, ?, 1, 1, 0, ?, 'split_2')
                \"\"\", (data_raw, desc_trans_2, val_pago_2, c2_nome, c2_id, motivo_desc))"""

assert alvo_editar in web_content, "alvo_editar não encontrado em web_app.py"
web_content = web_content.replace(alvo_editar, rep_editar)

with open('web_app.py', 'w', encoding='utf-8') as f:
    f.write(web_content)
print("web_app.py atualizado com sucesso!")

# =========================================================================
# 2. templates/lancamentos.html
# =========================================================================
with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    lanc_content = f.read()

# 2.1 Remover badges de economia e desconto poluidor em abastecimentos na linha individual
alvo_desc_individual = """                  {% if t.economia_badge %}
                  <span class="inline-flex items-center gap-1 mt-0.5 px-1.5 py-0.2 rounded-full text-[10px] font-bold bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20">
                    <svg class="w-3 h-3 text-emerald-500" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M9.568 3H5.25A2.25 2.25 0 0 0 3 5.25v4.318c0 .597.237 1.17.659 1.591l9.581 9.581c.699.699 1.78.872 2.607.33a18.095 18.095 0 0 0 5.223-5.223c.542-.827.369-1.908-.33-2.607L11.16 3.66A2.25 2.25 0 0 0 9.568 3Z"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M6 6h.008v.008H6V6Z"/></svg>
                    <span>{{ t.economia_badge }}</span>
                  </span>
                  {% endif %}"""

assert alvo_desc_individual in lanc_content, "alvo_desc_individual não encontrado em lancamentos.html"
lanc_content = lanc_content.replace(alvo_desc_individual, "")

# 2.2 Condicionar badge de desconto para não poluir linhas de abastecimento
alvo_desconto = """                  {% if t.desconto > 0 %}
                  <span class="inline-block mt-0.5 px-1.5 py-0.2 rounded text-[9px] font-bold bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20" title="Desconto: {{ t.desconto | moeda }}{% if t.motivo_ajuste %} • {{ t.motivo_ajuste }}{% endif %}">
                    -{{ t.desconto | moeda }} Desc.
                  </span>
                  {% endif %}"""

rep_desconto = """                  {% if t.desconto > 0 and 'abastec' not in t.descricao.lower() and 'combust' not in t.categoria.lower() %}
                  <span class="inline-block mt-0.5 px-1.5 py-0.2 rounded text-[9px] font-bold bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20" title="Desconto: {{ t.desconto | moeda }}{% if t.motivo_ajuste %} • {{ t.motivo_ajuste }}{% endif %}">
                    -{{ t.desconto | moeda }} Desc.
                  </span>
                  {% endif %}"""

# Substitui tanto no bloco principal quanto no bloco de atrasadas
lanc_content = lanc_content.replace(alvo_desconto, rep_desconto)

# 2.3 Categoria / Subcategoria em 2 níveis com fallback inteligente para Combustível
alvo_cat_desktop = """            <!-- Categoria (Desktop) -->
            <td class="py-3 px-3 sm:px-4 hidden sm:table-cell text-slate-600 dark:text-slate-300">
              <div class="font-medium">{{ t.categoria }}</div>
              {% if t.subcategoria %}
              <div class="text-[10px] text-slate-400 dark:text-slate-500 font-semibold">↳ {{ t.subcategoria }}</div>
              {% endif %}
            </td>"""

rep_cat_desktop = """            <!-- Categoria (Desktop) -->
            <td class="py-3 px-3 sm:px-4 hidden sm:table-cell text-slate-600 dark:text-slate-300">
              <div class="font-medium">{{ t.categoria }}</div>
              {% if t.subcategoria %}
              <div class="text-[10px] text-slate-400 dark:text-slate-500 font-semibold">↳ {{ t.subcategoria }}</div>
              {% elif 'combust' in t.categoria.lower() or 'abastec' in t.descricao.lower() or 'veículo' in t.categoria.lower() or 'veiculo' in t.categoria.lower() %}
              <div class="text-[10px] text-slate-400 dark:text-slate-500 font-semibold">↳ Combustível</div>
              {% endif %}
            </td>"""

# Substitui tanto no bloco principal quanto no bloco de atrasadas
lanc_content = lanc_content.replace(alvo_cat_desktop, rep_cat_desktop)

# 2.4 Limpeza de exibição da descrição caso venha resíduo com litragem na tabela
alvo_desc_texto = """                    <p class="font-semibold text-slate-900 dark:text-slate-200 group-hover:text-emerald-600 dark:group-hover:text-white transition leading-tight">
                      {{ t.descricao }}
                    </p>"""

rep_desc_texto = """                    <p class="font-semibold text-slate-900 dark:text-slate-200 group-hover:text-emerald-600 dark:group-hover:text-white transition leading-tight">
                      {% if 'abastecimento' in t.descricao.lower() and '(' in t.descricao and 'L)' in t.descricao %}
                        {% if 'etanol' in t.descricao.lower() %}Abastecimento - Etanol{% elif 'gasolina' in t.descricao.lower() %}Abastecimento - Gasolina{% else %}Abastecimento{% endif %}
                      {% else %}
                        {{ t.descricao }}
                      {% endif %}
                    </p>"""

lanc_content = lanc_content.replace(alvo_desc_texto, rep_desc_texto)

with open('templates/lancamentos.html', 'w', encoding='utf-8') as f:
    f.write(lanc_content)
print("templates/lancamentos.html atualizado com sucesso!")
