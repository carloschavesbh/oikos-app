import sys

with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    text = f.read()

old_badge_e_btn = """          {% if is_fatura_atual %}
          <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/15 text-amber-600 dark:text-amber-400 border border-amber-500/20">
            <span class="w-1.5 h-1.5 rounded-full bg-amber-500"></span> Fatura Atual (Aberta)
          </span>
          {% elif is_fatura_futura %}
          <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-blue-500/15 text-blue-600 dark:text-blue-400 border border-blue-500/20">
            <span class="w-1.5 h-1.5 rounded-full bg-blue-500"></span> Fatura Prevista
          </span>
          {% else %}
          <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-500/15 text-slate-600 dark:text-slate-400 border border-slate-500/20">
            <span class="w-1.5 h-1.5 rounded-full bg-slate-500"></span> Fatura Fechada
          </span>
          {% endif %}
        </div>

        <div class="flex items-center gap-3">
          {% if not is_fatura_atual %}
          <a href="/cartoes?c={{ crd.id }}"
             class="text-[11px] font-semibold text-orange-600 dark:text-orange-400 hover:underline flex items-center gap-1">
            <span>↩</span> Fatura Atual
          </a>
          {% endif %}
          <span class="text-xs text-slate-500 dark:text-slate-400">
            Total desta fatura: <strong class="text-slate-900 dark:text-white font-black text-xs sm:text-sm">{{ crd.total_fatura | moeda }}</strong>
          </span>
          {% if crd.total_fatura > 0 %}
          <button type="button"
                  onclick="pagarFaturaCartao()"
                  class="px-2.5 py-1 rounded-lg text-xs font-bold bg-emerald-600 hover:bg-emerald-500 text-white shadow-sm transition flex items-center gap-1 cursor-pointer">
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
            <span>Pagar Fatura</span>
          </button>
          {% endif %}"""

new_badge_e_btn = """          {% if crd.is_fatura_paga %}
          <span class="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-[10px] font-bold bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20 shadow-2xs">
            <span class="w-1.5 h-1.5 rounded-full bg-emerald-500"></span> Fatura Paga
          </span>
          {% elif is_fatura_atual %}
          <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-amber-500/15 text-amber-600 dark:text-amber-400 border border-amber-500/20">
            <span class="w-1.5 h-1.5 rounded-full bg-amber-500"></span> Fatura Atual (Aberta)
          </span>
          {% elif is_fatura_futura %}
          <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-blue-500/15 text-blue-600 dark:text-blue-400 border border-blue-500/20">
            <span class="w-1.5 h-1.5 rounded-full bg-blue-500"></span> Fatura Prevista
          </span>
          {% else %}
          <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] font-bold bg-slate-500/15 text-slate-600 dark:text-slate-400 border border-slate-500/20">
            <span class="w-1.5 h-1.5 rounded-full bg-slate-500"></span> Fatura Fechada
          </span>
          {% endif %}
        </div>

        <div class="flex items-center gap-3">
          {% if not is_fatura_atual %}
          <a href="/cartoes?c={{ crd.id }}"
             class="text-[11px] font-semibold text-orange-600 dark:text-orange-400 hover:underline flex items-center gap-1">
            <span>↩</span> Fatura Atual
          </a>
          {% endif %}
          <span class="text-xs text-slate-500 dark:text-slate-400">
            Total desta fatura: <strong class="text-slate-900 dark:text-white font-black text-xs sm:text-sm">{{ crd.total_fatura | moeda }}</strong>
          </span>
          {% if crd.is_fatura_paga %}
          <div class="flex items-center gap-1.5">
            <span class="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-bold bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30">
              <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
              <span>✓ Fatura Paga</span>
            </span>
            <button type="button"
                    onclick="desfazerPagamentoFaturaCartao()"
                    title="Estornar liquidação e reabrir esta fatura"
                    class="px-2 py-1 rounded-lg text-[11px] font-semibold text-slate-500 dark:text-slate-400 hover:text-amber-600 dark:hover:text-amber-400 hover:bg-slate-100 dark:hover:bg-slate-800 transition cursor-pointer flex items-center gap-1">
              <span>↩</span> Desfazer
            </button>
          </div>
          {% elif crd.total_fatura > 0 %}
          <button type="button"
                  onclick="pagarFaturaCartao()"
                  class="px-2.5 py-1 rounded-lg text-xs font-bold bg-emerald-600 hover:bg-emerald-500 text-white shadow-sm transition flex items-center gap-1 cursor-pointer">
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
            <span>Pagar Fatura</span>
          </button>
          {% endif %}"""

if old_badge_e_btn in text:
    text = text.replace(old_badge_e_btn, new_badge_e_btn, 1)
    with open('templates/cartoes.html', 'w', encoding='utf-8') as f:
        f.write(text)
    print("SUCCESS: Badge e botao patched in cartoes.html!")
else:
    print("ERROR: old_badge_e_btn not found!")

