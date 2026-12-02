# -*- coding: utf-8 -*-
import os

with open("templates/lancamentos.html", "r", encoding="utf-8") as f:
    html = f.read()

# Bloco do loop transacoes a ser substituído
trecho_loop_novo = '''          <!-- TRANSAÇÕES DO MÊS SELECIONADO -->
          {% for t in transacoes %}
          {% if t.is_grupo %}
          <!-- LINHA RESUMO AGRUPADA: {{ t.tipo_grupo | upper }} -->
          <tr class="linha-transacao hover:bg-slate-50 dark:hover:bg-slate-800/30 transition group border-l-4 {% if t.tipo_grupo == 'cartao' %}border-l-indigo-500 bg-indigo-500/5 dark:bg-indigo-500/5{% else %}border-l-purple-500 bg-purple-500/5 dark:bg-purple-500/5{% endif %}" 
              data-tipo="despesa" 
              data-pago="{% if t.pago == 1 %}1{% elif t.situacao == 'parcial' %}parcial{% else %}0{% endif %}" 
              data-atrasada="{% if t.is_atrasada %}1{% else %}0{% endif %}"
              data-is-pagaleve="{% if t.tipo_grupo == 'pagaleve' %}1{% else %}0{% endif %}"
              data-mes-passado="0"
              data-grupo-id="{{ t.grupo_id }}"
              data-texto="{{ t.texto_busca }}"
              id="linha-grupo-{{ t.grupo_id }}">
            
            <!-- Data -->
            <td class="py-3 px-3 sm:px-4 whitespace-nowrap font-mono text-xs {% if t.is_atrasada %}text-rose-600 dark:text-rose-400 font-bold{% else %}text-slate-500 dark:text-slate-400{% endif %}">
              {{ t.data_formatada }}
              {% if t.is_atrasada %}
              <span class="block text-[9px] font-bold text-rose-500">Vencida</span>
              {% endif %}
            </td>

            <!-- Descrição e ações de expansão inline -->
            <td class="py-3 px-3 sm:px-4">
              <div class="flex items-start gap-2.5">
                <span class="text-xl shrink-0 mt-0.5">
                  {% if t.tipo_grupo == 'cartao' %}💳{% else %}🛍️{% endif %}
                </span>
                <div class="min-w-0 flex-1">
                  <div class="flex flex-wrap items-center gap-2">
                    <p class="font-bold text-slate-900 dark:text-slate-100 group-hover:text-indigo-600 dark:group-hover:text-indigo-400 transition leading-tight text-sm">
                      {{ t.descricao }}
                    </p>
                    <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-extrabold {% if t.tipo_grupo == 'cartao' %}bg-indigo-500/15 text-indigo-700 dark:text-indigo-300 border border-indigo-500/30{% else %}bg-purple-500/15 text-purple-700 dark:text-purple-300 border border-purple-500/30{% endif %}">
                      {{ t.qtd_itens }} {% if t.tipo_grupo == 'cartao' %}compras{% else %}parcelas{% endif %}
                    </span>
                  </div>

                  <!-- Botões de expansão inline e atalho -->
                  <div class="mt-1.5 flex flex-wrap items-center gap-2">
                    <button type="button" 
                            onclick="toggleDetalhesGrupo('{{ t.grupo_id }}')" 
                            class="touch-target inline-flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-xs font-bold bg-white dark:bg-slate-800 hover:bg-slate-100 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 border border-slate-300/80 dark:border-slate-700 shadow-2xs transition active:scale-95 cursor-pointer">
                      <span id="seta-{{ t.grupo_id }}" class="text-[10px]">▼</span>
                      <span>Ver Compras ({{ t.qtd_itens }})</span>
                    </button>

                    <a href="{{ t.link_origem }}" 
                       class="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-semibold text-slate-500 dark:text-slate-400 hover:text-slate-800 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800 transition">
                      <span>Ver na aba {{ 'Cartões' if t.tipo_grupo == 'cartao' else 'Paga Leve' }}</span>
                      <span class="text-[10px]">➔</span>
                    </a>
                  </div>
                </div>
              </div>
            </td>

            <!-- Categoria (Desktop) -->
            <td class="py-3 px-3 sm:px-4 hidden sm:table-cell text-slate-600 dark:text-slate-300">
              <div class="font-medium">{{ t.categoria }}</div>
              <div class="text-[10px] text-slate-400 dark:text-slate-500 font-semibold">↳ {{ t.subcategoria }}</div>
            </td>

            <!-- Conta (Desktop) -->
            <td class="py-3 px-3 sm:px-4 hidden md:table-cell text-slate-500 dark:text-slate-400 text-xs whitespace-nowrap">
              <div class="inline-flex items-center gap-1.5">
                <img src="/static/img/bancos/{{ t.conta | icone_banco }}" onerror="this.onerror=null; this.src='/static/img/bancos/carteira.svg';" class="w-4 h-4 rounded-md object-contain shrink-0" alt="">
                <span>{{ t.conta }}</span>
              </div>
            </td>

            <!-- Valor Total -->
            <td class="py-3 px-3 sm:px-4 text-right whitespace-nowrap font-black text-sm text-slate-900 dark:text-slate-100">
              -{{ t.valor | moeda }}
            </td>

            <!-- Badge Status da Fatura / Grupo -->
            <td class="py-3 px-3 sm:px-4 text-center whitespace-nowrap">
              {% if t.situacao == 'paga' %}
              <span class="badge-status-pago inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20">
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> Paga
              </span>
              {% elif t.situacao == 'parcial' %}
              <span class="badge-status-pendente inline-flex flex-col items-center gap-0.5 px-2.5 py-1 rounded-lg text-[10px] font-bold bg-amber-500/15 text-amber-700 dark:text-amber-300 border border-amber-500/30" title="Pago: {{ t.valor_pago | moeda }} • Restante: {{ t.valor_pendente | moeda }}">
                <span class="inline-flex items-center gap-1">
                  <span class="w-1.5 h-1.5 rounded-full bg-amber-500"></span> Parcial
                </span>
                <span class="text-[9px] font-medium opacity-80">{{ t.valor_pago | moeda }} pago / {{ t.valor_pendente | moeda }} restante</span>
              </span>
              {% elif t.is_atrasada %}
              <span class="badge-status-pendente inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-rose-500/15 text-rose-600 dark:text-rose-400 border border-rose-500/25">
                <span class="w-1.5 h-1.5 rounded-full bg-rose-500 animate-pulse"></span> Vencida
              </span>
              {% else %}
              <span class="badge-status-pendente inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/15 text-amber-600 dark:text-amber-400 border border-amber-500/20">
                <span class="w-1.5 h-1.5 rounded-full bg-amber-500 animate-pulse"></span> Pendente
              </span>
              {% endif %}
            </td>

            <!-- Ações Compactas do Grupo -->
            <td class="py-3 px-3 sm:px-4 text-center whitespace-nowrap">
              <div class="inline-flex items-center gap-1.5">
                {% if t.valor_pendente > 0 %}
                <!-- Pagar Grupo Inteiro -->
                <button type="button"
                        onclick="baixarGrupo('{{ t.grupo_id }}', {{ t.transacao_ids_pendentes | tojson }}, '{{ t.descricao | replace("'", "\\'") }}', '{{ t.valor_pendente | moeda }}')" 
                        id="btn-acao-grupo-{{ t.grupo_id }}"
                        title="Registrar pagamento do grupo ({{ t.valor_pendente | moeda }})"
                        aria-label="Registrar pagamento de {{ t.descricao }}"
                        class="touch-target w-8 h-8 rounded-lg bg-emerald-500/15 hover:bg-emerald-500 text-emerald-600 dark:text-emerald-400 hover:text-white border border-emerald-500/30 flex items-center justify-center transition active:scale-95 shadow-xs focus:outline-none focus:ring-2 focus:ring-emerald-500 cursor-pointer">
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
                </button>
                {% elif t.situacao == 'paga' %}
                <!-- Desfazer Pagamento do Grupo Inteiro -->
                <button type="button"
                        onclick="desfazerGrupo('{{ t.grupo_id }}', {{ t.transacao_ids_pagos | tojson }}, '{{ t.descricao | replace("'", "\\'") }}', '{{ t.valor_pago | moeda }}')" 
                        id="btn-acao-grupo-{{ t.grupo_id }}"
                        title="Desfazer todos os pagamentos do grupo"
                        aria-label="Desfazer pagamentos de {{ t.descricao }}"
                        class="touch-target w-8 h-8 rounded-lg bg-amber-500/15 hover:bg-amber-500 text-amber-600 dark:text-amber-400 hover:text-white border border-amber-500/30 flex items-center justify-center transition active:scale-95 shadow-xs focus:outline-none focus:ring-2 focus:ring-amber-500 cursor-pointer">
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.2" d="M9 15 3 9m0 0 6-6M3 9h12a6 6 0 0 1 0 12h-3"/></svg>
                </button>
                {% endif %}

                <!-- Menu de Ações Secundárias ⋯ -->
                <div class="relative dropdown-acoes-menu inline-block">
                  <button type="button" 
                          onclick="toggleMenuAcoes(event, 'menu-grupo-{{ t.grupo_id }}')"
                          title="Mais opções do grupo"
                          aria-label="Mais opções para {{ t.descricao }}"
                          aria-haspopup="true"
                          class="touch-target w-8 h-8 rounded-lg bg-slate-100 dark:bg-slate-800/80 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border border-slate-200 dark:border-slate-700/60 flex items-center justify-center transition active:scale-95 focus:outline-none focus:ring-2 focus:ring-slate-400 cursor-pointer">
                    <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M6.75 12a.75.75 0 1 1-1.5 0 .75.75 0 0 1 1.5 0ZM12.75 12a.75.75 0 1 1-1.5 0 .75.75 0 0 1 1.5 0ZM18.75 12a.75.75 0 1 1-1.5 0 .75.75 0 0 1 1.5 0Z"/></svg>
                  </button>

                  <div id="menu-grupo-{{ t.grupo_id }}" 
                       class="menu-dropdown-conteudo hidden absolute right-0 top-full mt-1.5 w-52 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1 z-50 text-xs font-semibold text-slate-700 dark:text-slate-200 text-left">
                    <button type="button"
                            onclick="fecharTodosMenusAcoes(); toggleDetalhesGrupo('{{ t.grupo_id }}')"
                            class="w-full flex items-center gap-2 px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800 transition">
                      <svg class="w-3.5 h-3.5 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19.5 8.25l-7.5 7.5-7.5-7.5"/></svg>
                      <span>Expandir / Recolher Detalhes</span>
                    </button>

                    {% if t.valor_pendente > 0 %}
                    <button type="button"
                            onclick="fecharTodosMenusAcoes(); baixarGrupo('{{ t.grupo_id }}', {{ t.transacao_ids_pendentes | tojson }}, '{{ t.descricao | replace("'", "\\'") }}', '{{ t.valor_pendente | moeda }}')"
                            class="w-full flex items-center gap-2 px-3 py-2 text-emerald-600 dark:text-emerald-400 hover:bg-emerald-50 dark:hover:bg-emerald-950/40 transition">
                      <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
                      <span>Pagar Todos os Pendentes</span>
                    </button>
                    {% endif %}

                    {% if t.valor_pago > 0 %}
                    <button type="button"
                            onclick="fecharTodosMenusAcoes(); desfazerGrupo('{{ t.grupo_id }}', {{ t.transacao_ids_pagos | tojson }}, '{{ t.descricao | replace("'", "\\'") }}', '{{ t.valor_pago | moeda }}')"
                            class="w-full flex items-center gap-2 px-3 py-2 text-amber-600 dark:text-amber-400 hover:bg-amber-50 dark:hover:bg-amber-950/40 transition">
                      <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.2" d="M9 15 3 9m0 0 6-6M3 9h12a6 6 0 0 1 0 12h-3"/></svg>
                      <span>Desfazer Todos os Pagamentos</span>
                    </button>
                    {% endif %}

                    <a href="{{ t.link_origem }}"
                       class="w-full flex items-center gap-2 px-3 py-2 text-indigo-600 dark:text-indigo-400 hover:bg-indigo-50 dark:hover:bg-indigo-950/40 transition border-t border-slate-100 dark:border-slate-800">
                      <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.5 6H5.25A2.25 2.25 0 0 0 3 8.25v10.5A2.25 2.25 0 0 0 5.25 21h10.5A2.25 2.25 0 0 0 18 18.75V10.5m-10.5 6L21 3m0 0h-5.25M21 3v5.25"/></svg>
                      <span>Abrir Visão Especializada</span>
                    </a>
                  </div>
                </div>
              </div>
            </td>
          </tr>

          <!-- LINHA FILHA EXPANSÍVEL COM DETALHES DE CADA COMPRA/PARCELA DO GRUPO -->
          <tr id="detalhes-{{ t.grupo_id }}" class="hidden bg-slate-50/80 dark:bg-slate-900/60 border-y border-dashed border-slate-200 dark:border-slate-800">
            <td colspan="6" class="p-3 sm:p-4">
              <div class="rounded-xl border border-slate-200 dark:border-slate-800 bg-white/80 dark:bg-slate-900/80 p-3 shadow-inner">
                <div class="flex items-center justify-between pb-2 mb-2 border-b border-slate-200 dark:border-slate-800">
                  <span class="text-xs font-bold text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
                    <span>↳</span> Detalhamento individual de {{ t.descricao }} ({{ t.itens | length }} itens)
                  </span>
                  <span class="text-[11px] font-semibold text-slate-500">
                    Soma: {{ t.valor | moeda }}
                  </span>
                </div>

                <div class="space-y-2">
                  {% for it in t.itens %}
                  <div class="flex items-center justify-between gap-3 p-2 rounded-lg bg-slate-50 dark:bg-slate-800/40 hover:bg-slate-100/70 dark:hover:bg-slate-800/80 transition text-xs" id="linha-subitem-{{ it.id }}">
                    <div class="flex items-center gap-2.5 min-w-0">
                      <span class="font-mono text-slate-400 text-[11px] shrink-0">{{ it.data_formatada }}</span>
                      <div class="min-w-0">
                        <p class="font-semibold text-slate-800 dark:text-slate-200 truncate">{{ it.descricao }}</p>
                        <p class="text-[10px] text-slate-500">{{ it.categoria }}{% if it.subcategoria %} › {{ it.subcategoria }}{% endif %}</p>
                      </div>
                    </div>

                    <div class="flex items-center gap-2 shrink-0">
                      <span class="font-bold text-slate-900 dark:text-slate-100">{{ it.valor | moeda }}</span>

                      <!-- Status Individual -->
                      {% if it.pago == 1 %}
                      <span class="badge-status-pago inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[9px] font-bold bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20">
                        <span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> Pago
                      </span>
                      <button type="button" 
                              onclick="confirmarDesfazerPagamento({{ it.id }}, '{{ it.descricao | replace("'", "\\'") }}', '{{ it.valor | moeda }}')" 
                              title="Desfazer pagamento deste item individual" 
                              class="w-6 h-6 rounded bg-amber-500/15 hover:bg-amber-500 text-amber-600 dark:text-amber-400 hover:text-white flex items-center justify-center transition cursor-pointer">
                        <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.2" d="M9 15 3 9m0 0 6-6M3 9h12a6 6 0 0 1 0 12h-3"/></svg>
                      </button>
                      {% else %}
                      <span class="badge-status-pendente inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[9px] font-bold bg-amber-500/15 text-amber-600 dark:text-amber-400 border border-amber-500/20">
                        <span class="w-1.5 h-1.5 rounded-full bg-amber-500"></span> Pendente
                      </span>
                      <button type="button" 
                              onclick="baixarConta({{ it.id }}, '{{ it.descricao | replace("'", "\\'") }}')" 
                              title="Registrar pagamento deste item individual" 
                              class="w-6 h-6 rounded bg-emerald-500/15 hover:bg-emerald-500 text-emerald-600 dark:text-emerald-400 hover:text-white flex items-center justify-center transition cursor-pointer">
                        <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
                      </button>
                      {% endif %}
                    </div>
                  </div>
                  {% endfor %}
                </div>
              </div>
            </td>
          </tr>
          {% else %}
          <!-- LINHA INDIVIDUAL NORMAL -->
          <tr class="linha-transacao hover:bg-slate-50 dark:hover:bg-slate-800/30 transition group" 
              data-tipo="{{ t.tipo }}" 
              data-pago="{{ t.pago }}" 
              data-atrasada="{% if t.is_atrasada %}1{% else %}0{% endif %}"
              data-is-pagaleve="{% if t.is_pagaleve %}1{% else %}0{% endif %}"
              data-mes-passado="0"
              data-texto="{{ t.descricao | lower }} {{ t.categoria | lower }} {{ (t.subcategoria or '') | lower }} {{ t.conta | lower }} {{ (t.titular or '') | lower }} {% if t.is_pagaleve %}pagaleve侵paga leve parcela {{ t.numero_parcela }}/{{ t.total_parcelas_compra }}{% endif %}"
              id="linha-tr-{{ t.id }}">
            
            <!-- Data -->
            <td class="py-3 px-3 sm:px-4 whitespace-nowrap font-mono text-xs {% if t.is_atrasada %}text-rose-600 dark:text-rose-400 font-bold{% else %}text-slate-500 dark:text-slate-400{% endif %}">
              {{ t.data_formatada }}
              {% if t.is_atrasada %}
              <span class="block text-[9px] font-bold text-rose-500">Vencida</span>
              {% endif %}
            </td>

            <!-- Descrição e ícone -->
            <td class="py-3 px-3 sm:px-4">
              <div class="flex items-center gap-2">
                <span class="text-base shrink-0">{{ t.categoria | icone_cat }}</span>
                <div>
                  <p class="font-semibold text-slate-900 dark:text-slate-200 group-hover:text-emerald-600 dark:group-hover:text-white transition leading-tight">
                    {{ t.descricao }}
                  </p>
                  <p class="text-[10px] text-slate-500 dark:text-slate-400 sm:hidden flex items-center gap-1 mt-0.5">
                    <span>{{ t.categoria }}{% if t.subcategoria %} › {{ t.subcategoria }}{% endif %} •</span>
                    <img src="/static/img/bancos/{{ t.conta | icone_banco }}" onerror="this.onerror=null; this.src='/static/img/bancos/carteira.svg';" class="w-3.5 h-3.5 rounded-xs inline-block object-contain" alt="">
                    <span>{{ t.conta }}</span>
                  </p>
                  {% if t.economia_badge %}
                  <span class="inline-block mt-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30">
                    🏷️ {{ t.economia_badge }}
                  </span>
                  {% endif %}
                  {% if t.is_pagaleve %}
                  <div class="mt-1 flex flex-wrap items-center gap-1.5">
                    <a href="{{ t.pagaleve_link }}" class="inline-flex items-center gap-1 px-2 py-0.5 rounded-md text-[10px] font-bold bg-purple-500/15 text-purple-600 dark:text-purple-300 border border-purple-500/30 hover:bg-purple-500/25 transition" title="Ver compra original no Paga Leve">
                      <span>🛍️ Paga Leve</span>
                      <span>•</span>
                      <span>Parcela {{ t.numero_parcela }}/{{ t.total_parcelas_compra }}</span>
                      <span>•</span>
                      <span>👤 {{ t.titular }}</span>
                      <span class="text-[9px] opacity-75">➔</span>
                    </a>
                  </div>
                  {% elif t.grupo_parcelamento %}
                    {% if 'fixa' in t.grupo_parcelamento or 'recorren' in t.grupo_parcelamento %}
                    <span class="inline-block mt-0.5 px-1.5 py-0.2 rounded text-[9px] font-bold bg-blue-500/10 text-blue-600 dark:text-blue-400 border border-blue-500/20">
                      Recorrente
                    </span>
                    {% else %}
                    <span class="inline-block mt-0.5 px-1.5 py-0.2 rounded text-[9px] font-bold bg-purple-500/10 text-purple-600 dark:text-purple-400 border border-purple-500/20">
                      Parcelado ({{ t.grupo_parcelamento }})
                    </span>
                    {% endif %}
                  {% endif %}
                  {% if t.juros > 0 %}
                  <span class="inline-block mt-0.5 px-1.5 py-0.2 rounded text-[9px] font-bold bg-rose-500/10 text-rose-600 dark:text-rose-400 border border-rose-500/20" title="Juros: {{ t.juros | moeda }}{% if t.motivo_ajuste %} • {{ t.motivo_ajuste }}{% endif %}">
                    +{{ t.juros | moeda }} Juros
                  </span>
                  {% endif %}
                  {% if t.desconto > 0 %}
                  <span class="inline-block mt-0.5 px-1.5 py-0.2 rounded text-[9px] font-bold bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20" title="Desconto: {{ t.desconto | moeda }}{% if t.motivo_ajuste %} • {{ t.motivo_ajuste }}{% endif %}">
                    -{{ t.desconto | moeda }} Desc.
                  </span>
                  {% endif %}
                </div>
              </div>
            </td>

            <!-- Categoria (Desktop) -->
            <td class="py-3 px-3 sm:px-4 hidden sm:table-cell text-slate-600 dark:text-slate-300">
              <div class="font-medium">{{ t.categoria }}</div>
              {% if t.subcategoria %}
              <div class="text-[10px] text-slate-400 dark:text-slate-500 font-semibold">↳ {{ t.subcategoria }}</div>
              {% endif %}
            </td>

            <!-- Conta (Desktop) -->
            <td class="py-3 px-3 sm:px-4 hidden md:table-cell text-slate-500 dark:text-slate-400 text-xs whitespace-nowrap">
              <div class="inline-flex items-center gap-1.5">
                <img src="/static/img/bancos/{{ t.conta | icone_banco }}" onerror="this.onerror=null; this.src='/static/img/bancos/carteira.svg';" class="w-4 h-4 rounded-md object-contain shrink-0" alt="">
                <span>{{ t.conta }}</span>
              </div>
            </td>

            <!-- Valor -->
            <td class="py-3 px-3 sm:px-4 text-right whitespace-nowrap font-bold {% if t.tipo == 'receita' %}text-emerald-600 dark:text-emerald-400{% else %}text-slate-900 dark:text-slate-200{% endif %}">
              {% if t.tipo == 'receita' %}+{% else %}-{% endif %}{{ t.valor | moeda }}
            </td>

            <!-- Badge Status -->
            <td class="py-3 px-3 sm:px-4 text-center whitespace-nowrap">
              {% if t.pago == 1 %}
              <span class="badge-status-pago inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20">
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> Pago
              </span>
              {% elif t.is_atrasada %}
              <span class="badge-status-pendente inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-rose-500/15 text-rose-600 dark:text-rose-400 border border-rose-500/25">
                <span class="w-1.5 h-1.5 rounded-full bg-rose-500 animate-pulse"></span> Atrasada
              </span>
              {% else %}
              <span class="badge-status-pendente inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/15 text-amber-600 dark:text-amber-400 border border-amber-500/20">
                <span class="w-1.5 h-1.5 rounded-full bg-amber-500 animate-pulse"></span> Pendente
              </span>
              {% endif %}
            </td>

            <!-- Ações Compactas -->
            <td class="py-3 px-3 sm:px-4 text-center whitespace-nowrap">
              <div class="inline-flex items-center gap-1.5">
                <!-- Ação Primária Compacta (Pagar ou Desfazer) -->
                {% if t.tipo == 'despesa' and t.pago == 1 %}
                <button type="button"
                        onclick="confirmarDesfazerPagamento({{ t.id }}, '{{ t.descricao | replace("'", "\\'") }}', '{{ t.valor | moeda }}')" 
                        id="btn-acao-{{ t.id }}"
                        title="Desfazer pagamento (reverter para pendente)"
                        aria-label="Desfazer pagamento de {{ t.descricao }}"
                        class="touch-target w-8 h-8 rounded-lg bg-amber-500/15 hover:bg-amber-500 text-amber-600 dark:text-amber-400 hover:text-white border border-amber-500/30 flex items-center justify-center transition active:scale-95 shadow-xs focus:outline-none focus:ring-2 focus:ring-amber-500 cursor-pointer">
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.2" d="M9 15 3 9m0 0 6-6M3 9h12a6 6 0 0 1 0 12h-3"/></svg>
                </button>
                {% elif t.tipo == 'despesa' %}
                <button type="button"
                        onclick="baixarConta({{ t.id }}, '{{ t.descricao | replace("'", "\\'") }}')" 
                        id="btn-acao-{{ t.id }}"
                        title="Registrar pagamento"
                        aria-label="Registrar pagamento de {{ t.descricao }}"
                        class="touch-target w-8 h-8 rounded-lg bg-emerald-500/15 hover:bg-emerald-500 text-emerald-600 dark:text-emerald-400 hover:text-white border border-emerald-500/30 flex items-center justify-center transition active:scale-95 shadow-xs focus:outline-none focus:ring-2 focus:ring-emerald-500 cursor-pointer">
                  <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
                </button>
                {% endif %}

                <!-- Menu de Ações Secundárias ⋯ -->
                <div class="relative dropdown-acoes-menu inline-block">
                  <button type="button" 
                          onclick="toggleMenuAcoes(event, 'menu-lanc-{{ t.id }}')"
                          title="Mais opções"
                          aria-label="Mais opções para {{ t.descricao }}"
                          aria-haspopup="true"
                          class="touch-target w-8 h-8 rounded-lg bg-slate-100 dark:bg-slate-800/80 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border border-slate-200 dark:border-slate-700/60 flex items-center justify-center transition active:scale-95 focus:outline-none focus:ring-2 focus:ring-slate-400 cursor-pointer">
                    <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M6.75 12a.75.75 0 1 1-1.5 0 .75.75 0 0 1 1.5 0ZM12.75 12a.75.75 0 1 1-1.5 0 .75.75 0 0 1 1.5 0ZM18.75 12a.75.75 0 1 1-1.5 0 .75.75 0 0 1 1.5 0Z"/></svg>
                  </button>

                  <div id="menu-lanc-{{ t.id }}" 
                       class="menu-dropdown-conteudo hidden absolute right-0 top-full mt-1.5 w-48 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1 z-50 text-xs font-semibold text-slate-700 dark:text-slate-200 text-left">
                    <button type="button"
                            onclick="fecharTodosMenusAcoes(); abrirModalEditarLancamentoDireto({{ t.id }})"
                            class="w-full flex items-center gap-2 px-3 py-2 hover:bg-slate-50 dark:hover:bg-slate-800 transition">
                      <svg class="w-3.5 h-3.5 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="m16.862 4.487 1.687-1.688a1.875 1.875 0 1 1 2.652 2.652L10.582 16.07a4.5 4.5 0 0 1-1.897 1.13L6 18l.8-2.685a4.5 4.5 0 0 1 1.13-1.897l8.932-8.931Zm0 0L19.5 7.125M18 14v4.75A2.25 2.25 0 0 1 15.75 21H5.25A2.25 2.25 0 0 1 3 18.75V8.25A2.25 2.25 0 0 1 5.25 6H10"/></svg>
                      <span>Editar Lançamento</span>
                    </button>

                    <div id="item-menu-desfazer-container-{{ t.id }}">
                      {% if t.pago == 1 %}
                      <button type="button"
                              onclick="fecharTodosMenusAcoes(); confirmarDesfazerPagamento({{ t.id }}, '{{ t.descricao | replace("'", "\\'") }}', '{{ t.valor | moeda }}')"
                              class="w-full flex items-center gap-2 px-3 py-2 text-amber-600 dark:text-amber-400 hover:bg-amber-50 dark:hover:bg-amber-950/40 transition">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.2" d="M9 15 3 9m0 0 6-6M3 9h12a6 6 0 0 1 0 12h-3"/></svg>
                        <span>Desfazer Pagamento</span>
                      </button>
                      {% elif t.tipo == 'despesa' %}
                      <button type="button"
                              onclick="fecharTodosMenusAcoes(); baixarConta({{ t.id }}, '{{ t.descricao | replace("'", "\\'") }}')"
                              class="w-full flex items-center gap-2 px-3 py-2 text-emerald-600 dark:text-emerald-400 hover:bg-emerald-50 dark:hover:bg-emerald-950/40 transition">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
                        <span>Registrar Pagamento</span>
                      </button>
                      {% endif %}
                    </div>

                    <button type="button"
                            onclick="fecharTodosMenusAcoes(); excluirLancamento({{ t.id }}, '{{ t.descricao | replace("'", "\\'") }}')"
                            class="w-full flex items-center gap-2 px-3 py-2 text-rose-500 hover:bg-rose-50 dark:hover:bg-rose-950/40 transition border-t border-slate-100 dark:border-slate-800/80">
                      <svg class="w-3.5 h-3.5 text-rose-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="m14.74 9-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 0 1-2.244 2.077H8.084a2.25 2.25 0 0 1-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 0 0-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 0 1 3.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 0 0-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 0 0-7.5 0"/></svg>
                      <span>Excluir Lançamento</span>
                    </button>
                  </div>
                </div>

                <!-- Botão oculto com atributos para abrir modal de edição -->
                <button type="button"
                        id="btn-edit-trigger-{{ t.id }}"
                        class="hidden"
                        onclick="abrirModalEditarLancamento(this)"
                        data-id="{{ t.id }}"
                        data-data="{{ t.data }}"
                        data-tipo="{{ t.tipo }}"
                        data-valor="{{ t.valor }}"
                        data-descricao="{{ t.descricao }}"
                        data-categoria="{{ t.categoria }}"
                        data-subcategoria="{{ t.subcategoria or '' }}"
                        data-conta="{{ t.conta }}"
                        data-pago="{{ t.pago }}"
                        data-juros="{{ t.juros }}"
                        data-desconto="{{ t.desconto }}"
                        data-motivo="{{ t.motivo_ajuste }}"></button>
              </div>
            </td>
          </tr>
          {% endif %}
          {% endfor %}'''

# Substituição do trecho do loop
alvo_loop = '''          <!-- TRANSAÇÕES DO MÊS SELECIONADO -->
          {% for t in transacoes %}
          <tr class="linha-transacao hover:bg-slate-50 dark:hover:bg-slate-800/30 transition group"'''

idx_start = html.find(alvo_loop)
if idx_start == -1:
    print("ERRO: Início do loop não localizado!")
    exit(1)

# Encontrar o {% endfor %} que encerra o loop de transacoes
alvo_fim = "          {% endfor %}\n        </tbody>"
idx_end = html.find(alvo_fim, idx_start)
if idx_end == -1:
    print("ERRO: Fim do loop não localizado!")
    exit(1)

html_novo = html[:idx_start] + trecho_loop_novo + html[idx_end + len("          {% endfor %}"):]

# Agora adicionar funções JS e ajustar filtrarTabela
# Vamos verificar a função filtrarTabela
alvo_filtrar_tabela = '''  function filtrarTabela() {
    const termo = document.getElementById('filtro-busca').value.toLowerCase().trim();
    const linhas = document.querySelectorAll('.linha-transacao');
    let visiveis = 0;

    linhas.forEach(linha => {
      const texto = linha.getAttribute('data-texto') || '';
      const tipo = linha.getAttribute('data-tipo') || '';
      const pago = linha.getAttribute('data-pago') === '1';
      const ehAtrasada = linha.getAttribute('data-atrasada') === '1';
      const ehMesPassado = linha.getAttribute('data-mes-passado') === '1';

      let atendeBusca = termo === '' || texto.includes(termo);
      let atendeFiltro = false;

      if (filtroStatusAtual === 'atrasadas') {
        atendeFiltro = ehAtrasada;
      } else if (filtroStatusAtual === 'pagaleve') {
        const isPl = linha.getAttribute('data-is-pagaleve') === '1';
        atendeFiltro = isPl;
      } else {
        if (ehMesPassado) {
          atendeFiltro = false;
        } else {
          let atendeTipo = (filtroTipoAtual === 'todos' || tipo === filtroTipoAtual);
          let atendeStatus = (filtroStatusAtual === 'todos' || 
                             (filtroStatusAtual === 'pago' && pago) || 
                             (filtroStatusAtual === 'pendente' && !pago));
          atendeFiltro = atendeTipo && atendeStatus;
        }
      }

      if (atendeBusca && atendeFiltro) {
        linha.style.display = '';
        visiveis++;
      } else {
        linha.style.display = 'none';
      }
    });'''

novo_filtrar_tabela = '''  function toggleDetalhesGrupo(grupoId) {
    const el = document.getElementById(`detalhes-${grupoId}`);
    const seta = document.getElementById(`seta-${grupoId}`);
    if (el) {
      const oculto = el.classList.contains('hidden');
      if (oculto) {
        el.classList.remove('hidden');
        if (seta) seta.textContent = '▲';
      } else {
        el.classList.add('hidden');
        if (seta) seta.textContent = '▼';
      }
    }
  }

  async function baixarGrupo(grupoId, ids, desc, val) {
    if (!ids || ids.length === 0) return;
    const msg = `Deseja registrar o pagamento de todos os ${ids.length} itens pendentes de "${desc}" (${val})?`;
    if (!confirm(msg)) return;

    const btn = document.getElementById(`btn-acao-grupo-${grupoId}`);
    if (btn) {
      btn.disabled = true;
      btn.classList.add('opacity-50');
    }

    try {
      const res = await fetch('/api/grupo/baixar', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ transacao_ids: ids })
      });
      const data = await res.json();
      if (data.sucesso) {
        showToast('Baixa de Grupo Concluída!', data.mensagem);
        setTimeout(() => window.location.reload(), 600);
      } else {
        showToast('Erro ao Baixar Grupo', data.erro || 'Falha na operação', true);
        if (btn) { btn.disabled = false; btn.classList.remove('opacity-50'); }
      }
    } catch (err) {
      showToast('Erro de Conexão', err.message, true);
      if (btn) { btn.disabled = false; btn.classList.remove('opacity-50'); }
    }
  }

  async function desfazerGrupo(grupoId, ids, desc, val) {
    if (!ids || ids.length === 0) return;
    const msg = `Deseja desfazer o pagamento de todos os ${ids.length} itens de "${desc}" (${val}) e retornar para pendente?`;
    if (!confirm(msg)) return;

    const btn = document.getElementById(`btn-acao-grupo-${grupoId}`);
    if (btn) {
      btn.disabled = true;
      btn.classList.add('opacity-50');
    }

    try {
      const res = await fetch('/api/grupo/desfazer', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ transacao_ids: ids, motivo: `Reversão em grupo de ${desc}` })
      });
      const data = await res.json();
      if (data.sucesso) {
        showToast('Pagamentos do Grupo Desfeitos!', data.mensagem);
        setTimeout(() => window.location.reload(), 600);
      } else {
        showToast('Erro ao Desfazer Grupo', data.erro || 'Falha na operação', true);
        if (btn) { btn.disabled = false; btn.classList.remove('opacity-50'); }
      }
    } catch (err) {
      showToast('Erro de Conexão', err.message, true);
      if (btn) { btn.disabled = false; btn.classList.remove('opacity-50'); }
    }
  }

  function filtrarTabela() {
    const termo = document.getElementById('filtro-busca').value.toLowerCase().trim();
    const linhas = document.querySelectorAll('.linha-transacao');
    let visiveis = 0;

    linhas.forEach(linha => {
      const texto = linha.getAttribute('data-texto') || '';
      const tipo = linha.getAttribute('data-tipo') || '';
      const statusPago = linha.getAttribute('data-pago') || '0';
      const pago = (statusPago === '1');
      const ehAtrasada = linha.getAttribute('data-atrasada') === '1';
      const ehMesPassado = linha.getAttribute('data-mes-passado') === '1';
      const grupoId = linha.getAttribute('data-grupo-id');

      let atendeBusca = termo === '' || texto.includes(termo);
      let atendeFiltro = false;

      if (filtroStatusAtual === 'atrasadas') {
        atendeFiltro = ehAtrasada;
      } else if (filtroStatusAtual === 'pagaleve') {
        const isPl = linha.getAttribute('data-is-pagaleve') === '1';
        atendeFiltro = isPl;
      } else {
        if (ehMesPassado) {
          atendeFiltro = false;
        } else {
          let atendeTipo = (filtroTipoAtual === 'todos' || tipo === filtroTipoAtual);
          let atendeStatus = (filtroStatusAtual === 'todos' || 
                             (filtroStatusAtual === 'pago' && (pago || statusPago === 'paga')) || 
                             (filtroStatusAtual === 'pendente' && (!pago || statusPago === 'parcial')));
          atendeFiltro = atendeTipo && atendeStatus;
        }
      }

      if (atendeBusca && atendeFiltro) {
        linha.style.display = '';
        visiveis++;
      } else {
        linha.style.display = 'none';
        // Se a linha for ocultada, fechar e ocultar detalhes colapsados correspondentes
        if (grupoId) {
          const elDet = document.getElementById(`detalhes-${grupoId}`);
          if (elDet) elDet.classList.add('hidden');
          const seta = document.getElementById(`seta-${grupoId}`);
          if (seta) seta.textContent = '▼';
        }
      }
    });'''

if alvo_filtrar_tabela in html_novo:
    html_novo = html_novo.replace(alvo_filtrar_tabela, novo_filtrar_tabela)
    print("JS de grupo e filtrarTabela atualizados!")
else:
    print("Aviso: alvo_filtrar_tabela exato não encontrado, tentando flexível...")
    # Tentar substituição por function filtrarTabela
    idx_ft = html_novo.find("function filtrarTabela()")
    if idx_ft != -1:
        idx_ft_end = html_novo.find("const msgVazio = document.getElementById('msg-sem-lancamentos');", idx_ft)
        if idx_ft_end != -1:
            html_novo = html_novo[:idx_ft] + novo_filtrar_tabela + "\n\n    " + html_novo[idx_ft_end:]
            print("JS de grupo e filtrarTabela atualizados via busca flexível!")

with open("templates/lancamentos.html", "w", encoding="utf-8") as f:
    f.write(html_novo)

print("templates/lancamentos.html gravado com sucesso!")

