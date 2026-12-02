with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    c = f.read()

c = c.replace('\r\n', '\n')

old_part = """<div id="item-menu-desfazer-container-{{ t.id }}">
                      {% if t.pago == 1 %}
                      <button type="button"
                              onclick="fecharTodosMenusAcoes(); confirmarDesfazerPagamento({{ t.id }}, '{{ t.descricao | replace("'", "\\'") }}', '{{ t.valor | moeda }}')"
                              class="w-full flex items-center gap-2 px-3 py-2 text-amber-600 dark:text-amber-400 hover:bg-amber-50 dark:hover:bg-amber-950/40 transition">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.2" d="M9 15 3 9m0 0 6-6M3 9h12a6 6 0 0 1 0 12h-3"/></svg>
                        <span>Desfazer Pagamento</span>
                      </button>"""

new_part = """<div id="item-menu-desfazer-container-{{ t.id }}">
                      {% if t.pago == 1 %}
                      <button type="button"
                              onclick="fecharTodosMenusAcoes(); confirmarDesfazerPagamento({{ t.id }}, '{{ t.descricao | replace("'", "\\'") }}', '{{ t.valor | moeda }}', '{{ t.tipo }}')"
                              class="w-full flex items-center gap-2 px-3 py-2 text-amber-600 dark:text-amber-400 hover:bg-amber-50 dark:hover:bg-amber-950/40 transition">
                        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.2" d="M9 15 3 9m0 0 6-6M3 9h12a6 6 0 0 1 0 12h-3"/></svg>
                        <span>{% if t.tipo == 'receita' %}Desfazer Recebimento{% else %}Desfazer Pagamento{% endif %}</span>
                      </button>"""

if old_part in c:
    c = c.replace(old_part, new_part)
    with open('templates/lancamentos.html', 'w', encoding='utf-8') as f:
        f.write(c)
    print('[OK] Menu dropdown atualizado com sucesso!')
else:
    print('old_part nao encontrado, checando diferencas')

