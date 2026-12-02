import sys

# 1. ATUALIZAR web_app.py
with open('web_app.py', 'r', encoding='utf-8') as f:
    web = f.read()

# No loop de compras de web_app.py, incluir grupo_parcelamento e is_fixo
alvo_compras_append = '''            compras.append({
                "id": it["id"],
                "data": dt_venc_str,
                "data_vencimento": dt_venc_str,
                "data_vencimento_formatada": dt_venc_fmt,
                "data_compra": dt_compra_str,
                "data_compra_formatada": dt_compra_fmt,
                "data_formatada": dt_compra_fmt,  # Coluna agora exibe data da realização da compra
                "descricao": it["descricao"],
                "descricao_limpa": limpar_descricao_parcela(it["descricao"]),
                "valor": val,
                "categoria": it["categoria"] or "Cartão",
                "conta": it["conta"],
                "pago": 1 if it["pago"] == 1 else 0,
                "numero_parcela": it["numero_parcela"],
                "total_parcelas_compra": it["total_parcelas_compra"],
                "titular": it["titular"] or titular_cartao,
                "juros": float(it["juros"] or 0.0)
            })'''

subst_compras_append = '''            grupo_parc = str(it["grupo_parcelamento"] or "").strip()
            desc_lower = str(it["descricao"] or "").lower()
            is_fixo = (
                grupo_parc.startswith("fixa_") or
                grupo_parc.startswith("recorrencia_") or
                grupo_parc.startswith("fixo_") or
                "wellhub" in desc_lower or
                (not it["numero_parcela"] and it["total_parcelas_compra"] and "fixa" in grupo_parc.lower())
            )

            compras.append({
                "id": it["id"],
                "data": dt_venc_str,
                "data_vencimento": dt_venc_str,
                "data_vencimento_formatada": dt_venc_fmt,
                "data_compra": dt_compra_str,
                "data_compra_formatada": dt_compra_fmt,
                "data_formatada": dt_compra_fmt,  # Coluna agora exibe data da realização da compra
                "descricao": it["descricao"],
                "descricao_limpa": limpar_descricao_parcela(it["descricao"]),
                "valor": val,
                "categoria": it["categoria"] or "Cartão",
                "conta": it["conta"],
                "pago": 1 if it["pago"] == 1 else 0,
                "numero_parcela": it["numero_parcela"],
                "total_parcelas_compra": it["total_parcelas_compra"],
                "grupo_parcelamento": grupo_parc,
                "is_fixo": is_fixo,
                "titular": it["titular"] or titular_cartao,
                "juros": float(it["juros"] or 0.0)
            })'''

assert alvo_compras_append in web, 'Alvo compras append nao encontrado em web_app.py'
web = web.replace(alvo_compras_append, subst_compras_append, 1)

# Suporte a PUT /api/cartoes/{cartao_id}
alvo_rota_salvar = '''@app.post("/api/cartoes/salvar")
@app.post("/cartoes/salvar")
async def api_salvar_cartao(request: Request):'''

subst_rota_salvar = '''@app.put("/api/cartoes/{cartao_id_param}")
@app.post("/api/cartoes/{cartao_id_param}")
@app.post("/api/cartoes/salvar")
@app.post("/cartoes/salvar")
async def api_salvar_cartao(request: Request, cartao_id_param: Optional[int] = None):'''

assert alvo_rota_salvar in web, 'Alvo rota salvar nao encontrado em web_app.py'
web = web.replace(alvo_rota_salvar, subst_rota_salvar, 1)

# Usar cartao_id_param se id nao veio no corpo
alvo_cartao_id_check = '''        cartao_id_raw = data.get("id") or data.get("cartao_id")
        cartao_id = int(cartao_id_raw) if (cartao_id_raw and str(cartao_id_raw).strip().isdigit() and int(cartao_id_raw) > 0) else None'''

subst_cartao_id_check = '''        cartao_id_raw = data.get("id") or data.get("cartao_id") or cartao_id_param
        cartao_id = int(cartao_id_raw) if (cartao_id_raw and str(cartao_id_raw).strip().isdigit() and int(cartao_id_raw) > 0) else None'''

assert alvo_cartao_id_check in web, 'Alvo cartao id check nao encontrado em web_app.py'
web = web.replace(alvo_cartao_id_check, subst_cartao_id_check, 1)

with open('web_app.py', 'w', encoding='utf-8') as f:
    f.write(web)

print('SUCCESS: web_app.py atualizado com is_fixo e PUT /api/cartoes/{id}!')

# 2. ATUALIZAR templates/cartoes.html
with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    html = f.read()

# Ajuste da coluna PARCELA: renderizar "Fixo" para despesas fixas
alvo_td_parcela = '''                <td class="py-2 px-3 text-center whitespace-nowrap">
                  <span class="inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-mono font-bold bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-700">
                    {% if item.numero_parcela and item.total_parcelas_compra and item.total_parcelas_compra > 1 %}
                      {{ item.numero_parcela }}/{{ item.total_parcelas_compra }}
                    {% elif item.total_parcelas_compra and item.total_parcelas_compra > 1 %}
                      {{ item.total_parcelas_compra }}x
                    {% else %}
                      À vista
                    {% endif %}
                  </span>
                </td>'''

subst_td_parcela = '''                <td class="py-2.5 px-3 text-center whitespace-nowrap">
                  {% if item.is_fixo or (item.grupo_parcelamento and 'fixa' in item.grupo_parcelamento) or ('wellhub' in item.descricao.lower()) %}
                    <span class="text-xs px-2 py-0.5 rounded-full bg-slate-700/50 text-slate-300 font-medium">Fixo</span>
                  {% elif item.numero_parcela and item.total_parcelas_compra and item.total_parcelas_compra > 1 %}
                    <span class="inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-mono font-bold bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-700">
                      {{ item.numero_parcela }}/{{ item.total_parcelas_compra }}
                    </span>
                  {% elif item.total_parcelas_compra and item.total_parcelas_compra > 1 %}
                    <span class="inline-flex items-center px-1.5 py-0.5 rounded text-[10px] font-mono font-bold bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-700">
                      {{ item.total_parcelas_compra }}x
                    </span>
                  {% else %}
                    <span class="text-[11px] text-slate-400 dark:text-slate-500 font-medium">À vista</span>
                  {% endif %}
                </td>'''

assert alvo_td_parcela in html, 'Alvo td parcela nao encontrado em cartoes.html'
html = html.replace(alvo_td_parcela, subst_td_parcela, 1)

# Ajuste do botão Pagar Fatura
alvo_btn_pagar_fatura = '''          <button type="button"
                  onclick="pagarFaturaCartao()"
                  class="h-9 px-3.5 rounded-lg text-xs font-bold bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white shadow-xs transition flex items-center gap-1.5 cursor-pointer">
            <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
            <span>Pagar Fatura</span>
          </button>'''

subst_btn_pagar_fatura = '''          <button type="button"
                  onclick="pagarFaturaCartao()"
                  class="h-9 px-3.5 py-1.5 text-sm font-semibold rounded-lg bg-emerald-600 hover:bg-emerald-500 shadow-sm transition inline-flex items-center gap-1.5 cursor-pointer text-white active:scale-95">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
            <span>Pagar Fatura</span>
          </button>'''

assert alvo_btn_pagar_fatura in html, 'Alvo btn pagar fatura nao encontrado em cartoes.html'
html = html.replace(alvo_btn_pagar_fatura, subst_btn_pagar_fatura, 1)

# Ajuste da legenda do card de categorias: exibir "Fatura de Dezembro/2026"
alvo_legenda_donut = '<span>Fatura de {{ mes_nome }}</span>'
subst_legenda_donut = '<span>Fatura de {{ mes_nome }}/{{ ano_selecionado }}</span>'

assert alvo_legenda_donut in html, 'Alvo legenda donut nao encontrado em cartoes.html'
html = html.replace(alvo_legenda_donut, subst_legenda_donut, 1)

# Ajuste da função JS salvarCartao para chamar PUT /api/cartoes/{id}
alvo_js_salvar = '''    try {
      const resp = await fetch('/api/cartoes/salvar', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const res = await resp.json();
      if (resp.ok && res.sucesso) {
        window.location.href = `/cartoes?c=${res.cartao_id || ''}`;
      } else {'''

subst_js_salvar = '''    try {
      const cartaoId = payload.id;
      const url = cartaoId ? `/api/cartoes/${cartaoId}` : '/api/cartoes/salvar';
      const method = cartaoId ? 'PUT' : 'POST';
      const resp = await fetch(url, {
        method: method,
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      const res = await resp.json();
      if (resp.ok && res.sucesso) {
        window.location.href = `/cartoes?c=${res.cartao_id || cartaoId || ''}`;
      } else {'''

assert alvo_js_salvar in html, 'Alvo js salvar nao encontrado em cartoes.html'
html = html.replace(alvo_js_salvar, subst_js_salvar, 1)

# Gradiente dinâmico com realce no mockup do cartão
alvo_card_mockup_bg = '''style="background: linear-gradient(135deg, {{ crd.cor or '#ea580c' }} 0%, #0f172a 90%);"'''
subst_card_mockup_bg = '''style="background: linear-gradient(135deg, {{ crd.cor or '#ff7a00' }} 0%, #ea580c 45%, #0f172a 100%);"'''

assert alvo_card_mockup_bg in html, 'Alvo card mockup bg nao encontrado em cartoes.html'
html = html.replace(alvo_card_mockup_bg, subst_card_mockup_bg, 1)

with open('templates/cartoes.html', 'w', encoding='utf-8') as f:
    f.write(html)

print('SUCCESS: templates/cartoes.html atualizado!')

