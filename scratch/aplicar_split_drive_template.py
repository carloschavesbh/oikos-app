# -*- coding: utf-8 -*-
"""
Aplica as melhorias de split em templates/oikos_drive.html
"""
with open("templates/oikos_drive.html", "r", encoding="utf-8") as f:
    html = f.read()

# Normaliza para \n
html = html.replace("\r\n", "\n")

# -----------------------------------------------------------------------------
# 1. ATUALIZAR TABELA DE ABASTECIMENTOS (JINJA)
# -----------------------------------------------------------------------------
alvo_td_conta_antigo = """                  <span class="posto-nome">{{ a.posto }}</span>
                  <span class="text-[10px] px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400">{{ a.combustivel }}</span>
                  <span class="text-[10px] px-1.5 py-0.5 rounded bg-sky-500/10 text-sky-600 dark:text-sky-400 border border-sky-500/20 font-semibold">{{ a.conta }}</span>"""

alvo_td_conta_novo = """                  <span class="posto-nome">{{ a.posto }}</span>
                  <span class="text-[10px] px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400">{{ a.combustivel }}</span>
                  {% if a.split_pagamento and a.conta_2 %}
                  <span class="text-[10px] px-1.5 py-0.5 rounded bg-sky-500/10 text-sky-600 dark:text-sky-400 border border-sky-500/20 font-semibold" title="Pagamento Dividido">
                    💳 {{ a.conta }} ({{ a.valor_pago_1 | moeda }}) + {{ a.conta_2 }} ({{ a.valor_pago_2 | moeda }})
                  </span>
                  {% else %}
                  <span class="text-[10px] px-1.5 py-0.5 rounded bg-sky-500/10 text-sky-600 dark:text-sky-400 border border-sky-500/20 font-semibold">{{ a.conta }}</span>
                  {% endif %}"""

if alvo_td_conta_antigo in html:
    html = html.replace(alvo_td_conta_antigo, alvo_td_conta_novo, 1)
    print("1. Tabela Jinja atualizada com sucesso!")
else:
    print("ERRO: alvo_td_conta_antigo não encontrado.")

# -----------------------------------------------------------------------------
# 2. ATUALIZAR MODAL NOVO ABASTECIMENTO (modal-abastecer)
# -----------------------------------------------------------------------------
alvo_modal_abast_antigo = """      <!-- Posto e Conta de Pagamento -->
      <div class="grid grid-cols-2 gap-2.5">
        <div>
          <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider mb-1">Posto / Local</label>
          <input type="text" name="posto" id="abast-posto" value="Posto Calango Tango" placeholder="Ex: Posto Calango Tango" required
                 class="w-full px-3 py-2 bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl text-xs sm:text-sm text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
        </div>
        <div>
          <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider mb-1">Conta de Pagamento</label>
          <select name="conta" id="abast-conta" required
                  class="w-full px-3 py-2 bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl text-xs sm:text-sm text-slate-900 dark:text-white font-semibold focus:outline-none focus:border-emerald-500">
            <option value="Mercado Pago" selected>🏦 Mercado Pago</option>
            <option value="99Pay">🚕 99Pay</option>
            <option value="Dinheiro / Carteira">💵 Dinheiro / Carteira</option>
          </select>
        </div>
      </div>"""

alvo_modal_abast_novo = """      <!-- Posto e Conta de Pagamento / Split -->
      <div class="space-y-2.5">
        <div>
          <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider mb-1">Posto / Local</label>
          <input type="text" name="posto" id="abast-posto" value="Posto Calango Tango" placeholder="Ex: Posto Calango Tango" required
                 class="w-full px-3 py-2 bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl text-xs sm:text-sm text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
        </div>

        <!-- Bloco de Forma de Pagamento e Split -->
        <div class="p-3 bg-slate-50 dark:bg-slate-950/80 border border-slate-200 dark:border-slate-800 rounded-xl space-y-2.5">
          <div class="flex items-center justify-between">
            <label class="flex items-center gap-2 cursor-pointer select-none text-xs font-bold text-slate-700 dark:text-slate-300">
              <input type="checkbox" name="split_pagamento" id="abast-split-toggle" value="1" onchange="toggleSplitAbastecimento()" class="rounded text-emerald-600 focus:ring-emerald-500">
              <span>💳 Dividir pagamento em 2 contas</span>
            </label>
            <span class="text-[10px] text-slate-400 font-medium">Pix + Carteira / Saldo</span>
          </div>

          <!-- Conta Única Padrão -->
          <div id="bloco-conta-unica-abastecimento">
            <label class="block text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Conta de Pagamento</label>
            <select name="conta" id="abast-conta"
                    class="w-full px-3 py-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl text-xs sm:text-sm text-slate-900 dark:text-white font-semibold focus:outline-none focus:border-emerald-500">
              <option value="Mercado Pago" selected>🏦 Mercado Pago</option>
              <option value="99Pay">🚕 99Pay</option>
              <option value="Dinheiro / Carteira">💵 Dinheiro / Carteira</option>
            </select>
          </div>

          <!-- Bloco Dividido em 2 Contas -->
          <div id="bloco-split-abastecimento" class="hidden space-y-2.5 pt-2 border-t border-slate-200 dark:border-slate-800/80">
            <div class="grid grid-cols-2 gap-2">
              <div>
                <label class="block text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Conta 1 (Principal)</label>
                <select id="abast-conta-1" class="w-full px-2.5 py-1.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg text-xs font-semibold text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
                  <option value="Mercado Pago" selected>🏦 Mercado Pago</option>
                  <option value="99Pay">🚕 99Pay</option>
                  <option value="Dinheiro / Carteira">💵 Dinheiro / Carteira</option>
                </select>
              </div>
              <div>
                <label class="block text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Valor Conta 1 (R$)</label>
                <input type="number" step="0.01" min="0.01" id="abast-valor-pago-1" placeholder="Ex: 25.00" oninput="calcularSplitRestante('novo')"
                       class="w-full px-2.5 py-1.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg text-xs font-bold text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
              </div>
            </div>
            <div class="grid grid-cols-2 gap-2">
              <div>
                <label class="block text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Conta 2</label>
                <select id="abast-conta-2" class="w-full px-2.5 py-1.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg text-xs font-semibold text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
                  <option value="Dinheiro / Carteira" selected>💵 Dinheiro / Carteira</option>
                  <option value="Mercado Pago">🏦 Mercado Pago</option>
                  <option value="99Pay">🚕 99Pay</option>
                </select>
              </div>
              <div>
                <label class="block text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Valor Conta 2 (R$)</label>
                <input type="number" step="0.01" min="0.01" id="abast-valor-pago-2" placeholder="Ex: 10.00" oninput="validarSplitManual('novo')"
                       class="w-full px-2.5 py-1.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg text-xs font-bold text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
              </div>
            </div>
            <div id="abast-split-aviso" class="text-[10px] font-semibold text-slate-400">
              Total dividido: R$ 0,00 de R$ 0,00
            </div>
          </div>
        </div>
      </div>"""

if alvo_modal_abast_antigo in html:
    html = html.replace(alvo_modal_abast_antigo, alvo_modal_abast_novo, 1)
    print("2. Modal Novo Abastecimento atualizado com sucesso!")
else:
    print("ERRO: alvo_modal_abast_antigo não encontrado.")

# -----------------------------------------------------------------------------
# 3. ATUALIZAR MODAL EDITAR ABASTECIMENTO (modal-editar-abastecimento)
# -----------------------------------------------------------------------------
alvo_modal_edit_antigo = """      <!-- Conta e Hodômetro -->
      <div class="grid grid-cols-2 gap-2.5">
        <div>
          <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider mb-1">Conta de Pagamento</label>
          <select name="conta" id="edit-abast-conta" required
                  class="w-full px-3 py-2 bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl text-xs sm:text-sm text-slate-900 dark:text-white font-semibold focus:outline-none focus:border-emerald-500">
            <option value="Mercado Pago">🏦 Mercado Pago</option>
            <option value="99Pay">🚕 99Pay</option>
            <option value="Dinheiro / Carteira">💵 Dinheiro / Carteira</option>
          </select>
        </div>
        <div>
          <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider mb-1">Hodômetro Atual (km)</label>
          <input type="number" step="1" name="hodometro" id="edit-abast-hodometro" placeholder="Ex: 187755"
                 class="w-full px-3 py-2 bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl text-xs sm:text-sm text-slate-900 dark:text-white font-mono focus:outline-none focus:border-emerald-500">
        </div>
      </div>"""

alvo_modal_edit_novo = """      <!-- Hodômetro -->
      <div>
        <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 uppercase tracking-wider mb-1">Hodômetro Atual (km)</label>
        <input type="number" step="1" name="hodometro" id="edit-abast-hodometro" placeholder="Ex: 187755"
               class="w-full px-3 py-2 bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl text-xs sm:text-sm text-slate-900 dark:text-white font-mono focus:outline-none focus:border-emerald-500">
      </div>

      <!-- Bloco de Forma de Pagamento e Split (Edição) -->
      <div class="p-3 bg-slate-50 dark:bg-slate-950/80 border border-slate-200 dark:border-slate-800 rounded-xl space-y-2.5">
        <div class="flex items-center justify-between">
          <label class="flex items-center gap-2 cursor-pointer select-none text-xs font-bold text-slate-700 dark:text-slate-300">
            <input type="checkbox" name="split_pagamento" id="edit-abast-split-toggle" value="1" onchange="toggleSplitAbastecimentoEdit()" class="rounded text-emerald-600 focus:ring-emerald-500">
            <span>💳 Dividir pagamento em 2 contas</span>
          </label>
          <span class="text-[10px] text-slate-400 font-medium">Pix + Carteira / Saldo</span>
        </div>

        <!-- Conta Única na Edição -->
        <div id="edit-bloco-conta-unica">
          <label class="block text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Conta de Pagamento</label>
          <select name="conta" id="edit-abast-conta"
                  class="w-full px-3 py-2 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-xl text-xs sm:text-sm text-slate-900 dark:text-white font-semibold focus:outline-none focus:border-emerald-500">
            <option value="Mercado Pago">🏦 Mercado Pago</option>
            <option value="99Pay">🚕 99Pay</option>
            <option value="Dinheiro / Carteira">💵 Dinheiro / Carteira</option>
          </select>
        </div>

        <!-- Bloco Dividido em 2 Contas na Edição -->
        <div id="edit-bloco-split" class="hidden space-y-2.5 pt-2 border-t border-slate-200 dark:border-slate-800/80">
          <div class="grid grid-cols-2 gap-2">
            <div>
              <label class="block text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Conta 1 (Principal)</label>
              <select id="edit-abast-conta-1" class="w-full px-2.5 py-1.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg text-xs font-semibold text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
                <option value="Mercado Pago">🏦 Mercado Pago</option>
                <option value="99Pay">🚕 99Pay</option>
                <option value="Dinheiro / Carteira">💵 Dinheiro / Carteira</option>
              </select>
            </div>
            <div>
              <label class="block text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Valor Conta 1 (R$)</label>
              <input type="number" step="0.01" min="0.01" id="edit-abast-valor-pago-1" placeholder="Ex: 25.00" oninput="calcularSplitRestante('edit')"
                     class="w-full px-2.5 py-1.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg text-xs font-bold text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
            </div>
          </div>
          <div class="grid grid-cols-2 gap-2">
            <div>
              <label class="block text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Conta 2</label>
              <select id="edit-abast-conta-2" class="w-full px-2.5 py-1.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg text-xs font-semibold text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
                <option value="Dinheiro / Carteira">💵 Dinheiro / Carteira</option>
                <option value="Mercado Pago">🏦 Mercado Pago</option>
                <option value="99Pay">🚕 99Pay</option>
              </select>
            </div>
            <div>
              <label class="block text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Valor Conta 2 (R$)</label>
              <input type="number" step="0.01" min="0.01" id="edit-abast-valor-pago-2" placeholder="Ex: 10.00" oninput="validarSplitManual('edit')"
                     class="w-full px-2.5 py-1.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg text-xs font-bold text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
            </div>
          </div>
          <div id="edit-abast-split-aviso" class="text-[10px] font-semibold text-slate-400">
            Total dividido: R$ 0,00 de R$ 0,00
          </div>
        </div>
      </div>"""

if alvo_modal_edit_antigo in html:
    html = html.replace(alvo_modal_edit_antigo, alvo_modal_edit_novo, 1)
    print("3. Modal Editar Abastecimento atualizado com sucesso!")
else:
    print("ERRO: alvo_modal_edit_antigo não encontrado.")

# -----------------------------------------------------------------------------
# 4. FUNÇÕES JAVASCRIPT DE SUPORTE A SPLIT NO DRIVE
# -----------------------------------------------------------------------------
bloco_js_split = """
  // =========================================================================
  // SUPORTE A PAGAMENTO DIVIDIDO (SPLIT) - DRIVE
  // =========================================================================
  function toggleSplitAbastecimento() {
    const chk = document.getElementById('abast-split-toggle');
    const blocoSplit = document.getElementById('bloco-split-abastecimento');
    const blocoUnica = document.getElementById('bloco-conta-unica-abastecimento');
    if (!chk || !blocoSplit || !blocoUnica) return;

    if (chk.checked) {
      blocoSplit.classList.remove('hidden');
      blocoUnica.classList.add('hidden');
      calcularSplitRestante('novo');
    } else {
      blocoSplit.classList.add('hidden');
      blocoUnica.classList.remove('hidden');
    }
  }

  function toggleSplitAbastecimentoEdit() {
    const chk = document.getElementById('edit-abast-split-toggle');
    const blocoSplit = document.getElementById('edit-bloco-split');
    const blocoUnica = document.getElementById('edit-bloco-conta-unica');
    if (!chk || !blocoSplit || !blocoUnica) return;

    if (chk.checked) {
      blocoSplit.classList.remove('hidden');
      blocoUnica.classList.add('hidden');
      calcularSplitRestante('edit');
    } else {
      blocoSplit.classList.add('hidden');
      blocoUnica.classList.remove('hidden');
    }
  }

  function calcularSplitRestante(modo = 'novo') {
    const prefix = modo === 'edit' ? 'edit-abast-' : 'abast-';
    const totalEl = document.getElementById(`${prefix}valor-pago`);
    const v1El = document.getElementById(`${prefix}valor-pago-1`);
    const v2El = document.getElementById(`${prefix}valor-pago-2`);
    const avisoEl = document.getElementById(`${prefix}split-aviso`);

    const total = parseFloat(totalEl?.value || 0);
    let v1 = parseFloat(v1El?.value || 0);

    if (v1El && (!v1El.value || v1 <= 0)) {
      v1 = Math.round((total * 0.7) * 100) / 100;
      v1El.value = v1 > 0 ? v1.toFixed(2) : '';
    }

    const v2 = Math.max(0, Math.round((total - v1) * 100) / 100);
    if (v2El) v2El.value = v2 > 0 ? v2.toFixed(2) : '0.00';

    if (avisoEl) {
      const soma = Math.round((v1 + v2) * 100) / 100;
      const ok = Math.abs(soma - total) < 0.01 && total > 0;
      avisoEl.className = ok ? 'text-[10px] font-bold text-emerald-600 dark:text-emerald-400' : 'text-[10px] font-bold text-rose-500';
      avisoEl.textContent = `Total dividido: ${formatarMoeda(soma)} de ${formatarMoeda(total)} ${ok ? '✓' : '(Divergente)'}`;
    }
  }

  function validarSplitManual(modo = 'novo') {
    const prefix = modo === 'edit' ? 'edit-abast-' : 'abast-';
    const totalEl = document.getElementById(`${prefix}valor-pago`);
    const v1El = document.getElementById(`${prefix}valor-pago-1`);
    const v2El = document.getElementById(`${prefix}valor-pago-2`);
    const avisoEl = document.getElementById(`${prefix}split-aviso`);

    const total = parseFloat(totalEl?.value || 0);
    const v1 = parseFloat(v1El?.value || 0);
    const v2 = parseFloat(v2El?.value || 0);
    const soma = Math.round((v1 + v2) * 100) / 100;

    if (avisoEl) {
      const ok = Math.abs(soma - total) < 0.01 && total > 0;
      avisoEl.className = ok ? 'text-[10px] font-bold text-emerald-600 dark:text-emerald-400' : 'text-[10px] font-bold text-rose-500';
      avisoEl.textContent = `Total dividido: ${formatarMoeda(soma)} de ${formatarMoeda(total)} ${ok ? '✓' : '(Divergente)'}`;
    }
  }
"""

# Inserir antes de salvarAbastecimento
alvo_antes_salvar = "  async function salvarAbastecimento(event) {"
if alvo_antes_salvar in html:
    html = html.replace(alvo_antes_salvar, bloco_js_split + "\n  async function salvarAbastecimento(event) {", 1)
    print("4. JS de Split inserido com sucesso!")
else:
    print("ERRO: alvo_antes_salvar não encontrado.")

# -----------------------------------------------------------------------------
# 5. ATUALIZAR salvarAbastecimento
# -----------------------------------------------------------------------------
alvo_salvar_abast_antigo = """    const vpEl = document.getElementById('abast-valor-pago');
    const ltEl = document.getElementById('abast-litros');
    const vbEl = document.getElementById('abast-valor-bomba');
    const descEl = document.getElementById('abast-desconto');

    if (vpEl) fd.set('valor_pago', parseFloat(vpEl.value || 0).toFixed(2));
    if (ltEl) fd.set('litros', parseFloat(ltEl.value || 0).toFixed(3));
    if (vbEl && vbEl.value) fd.set('valor_bomba', parseFloat(vbEl.value || 0).toFixed(2));
    if (descEl && descEl.value) fd.set('desconto', parseFloat(descEl.value || 0).toFixed(2));"""

alvo_salvar_abast_novo = """    const vpEl = document.getElementById('abast-valor-pago');
    const ltEl = document.getElementById('abast-litros');
    const vbEl = document.getElementById('abast-valor-bomba');
    const descEl = document.getElementById('abast-desconto');
    const chkSplit = document.getElementById('abast-split-toggle');

    const totalPago = parseFloat(vpEl?.value || 0);
    if (vpEl) fd.set('valor_pago', totalPago.toFixed(2));
    if (ltEl) fd.set('litros', parseFloat(ltEl.value || 0).toFixed(3));
    if (vbEl && vbEl.value) fd.set('valor_bomba', parseFloat(vbEl.value || 0).toFixed(2));
    if (descEl && descEl.value) fd.set('desconto', parseFloat(descEl.value || 0).toFixed(2));

    if (chkSplit && chkSplit.checked) {
      const c1 = document.getElementById('abast-conta-1')?.value || 'Mercado Pago';
      const c2 = document.getElementById('abast-conta-2')?.value || 'Dinheiro / Carteira';
      const v1 = parseFloat(document.getElementById('abast-valor-pago-1')?.value || 0);
      const v2 = parseFloat(document.getElementById('abast-valor-pago-2')?.value || 0);

      if (v1 <= 0 || v2 <= 0) {
        showToast('Atenção', 'Informe valores válidos para ambas as contas.', true);
        btn.disabled = false;
        btn.textContent = 'Registrar Abastecimento';
        return;
      }
      if (Math.abs((v1 + v2) - totalPago) > 0.01) {
        showToast('Atenção', `A soma (R$ ${(v1+v2).toFixed(2)}) deve ser igual ao total pago (R$ ${totalPago.toFixed(2)}).`, true);
        btn.disabled = false;
        btn.textContent = 'Registrar Abastecimento';
        return;
      }

      fd.set('split_pagamento', '1');
      fd.set('conta', c1);
      fd.set('conta_2', c2);
      fd.set('valor_pago_1', v1.toFixed(2));
      fd.set('valor_pago_2', v2.toFixed(2));
    } else {
      fd.set('split_pagamento', '0');
      fd.set('conta', document.getElementById('abast-conta')?.value || 'Mercado Pago');
    }"""

if alvo_salvar_abast_antigo in html:
    html = html.replace(alvo_salvar_abast_antigo, alvo_salvar_abast_novo, 1)
    print("5. salvarAbastecimento atualizado com sucesso!")
else:
    print("ERRO: alvo_salvar_abast_antigo não encontrado.")

# -----------------------------------------------------------------------------
# 6. ATUALIZAR abrirModalEditarAbastecimento
# -----------------------------------------------------------------------------
alvo_abrir_edit_antigo = """    document.getElementById('edit-abast-posto').value = a.posto || '';
    document.getElementById('edit-abast-conta').value = a.conta || 'Mercado Pago';
    document.getElementById('edit-abast-hodometro').value = a.hodometro > 0 ? a.hodometro : '';"""

alvo_abrir_edit_novo = """    document.getElementById('edit-abast-posto').value = a.posto || '';
    document.getElementById('edit-abast-conta').value = a.conta || 'Mercado Pago';
    document.getElementById('edit-abast-hodometro').value = a.hodometro > 0 ? a.hodometro : '';

    const chkEditSplit = document.getElementById('edit-abast-split-toggle');
    const blocoEditSplit = document.getElementById('edit-bloco-split');
    const blocoEditUnica = document.getElementById('edit-bloco-conta-unica');

    if (a.split_pagamento == 1) {
      if (chkEditSplit) chkEditSplit.checked = true;
      if (blocoEditSplit) blocoEditSplit.classList.remove('hidden');
      if (blocoEditUnica) blocoEditUnica.classList.add('hidden');
      const selC1 = document.getElementById('edit-abast-conta-1');
      const selC2 = document.getElementById('edit-abast-conta-2');
      const inV1 = document.getElementById('edit-abast-valor-pago-1');
      const inV2 = document.getElementById('edit-abast-valor-pago-2');
      if (selC1) selC1.value = a.conta || 'Mercado Pago';
      if (selC2) selC2.value = a.conta_2 || 'Dinheiro / Carteira';
      if (inV1) inV1.value = a.valor_pago_1 ? Number(a.valor_pago_1).toFixed(2) : (a.valor_pago ? (a.valor_pago/2).toFixed(2) : '');
      if (inV2) inV2.value = a.valor_pago_2 ? Number(a.valor_pago_2).toFixed(2) : '';
      validarSplitManual('edit');
    } else {
      if (chkEditSplit) chkEditSplit.checked = false;
      if (blocoEditSplit) blocoEditSplit.classList.add('hidden');
      if (blocoEditUnica) blocoEditUnica.classList.remove('hidden');
    }"""

if alvo_abrir_edit_antigo in html:
    html = html.replace(alvo_abrir_edit_antigo, alvo_abrir_edit_novo, 1)
    print("6. abrirModalEditarAbastecimento atualizado com sucesso!")
else:
    print("ERRO: alvo_abrir_edit_antigo não encontrado.")

# -----------------------------------------------------------------------------
# 7. ATUALIZAR salvarEdicaoAbastecimento
# -----------------------------------------------------------------------------
alvo_salvar_edit_antigo = """    const vpEl = document.getElementById('edit-abast-valor-pago');
    const ltEl = document.getElementById('edit-abast-litros');
    const vbEl = document.getElementById('edit-abast-valor-bomba');
    const descEl = document.getElementById('edit-abast-desconto');

    if (vpEl) fd.set('valor_pago', parseFloat(vpEl.value || 0).toFixed(2));
    if (ltEl) fd.set('litros', parseFloat(ltEl.value || 0).toFixed(3));
    if (vbEl && vbEl.value) fd.set('valor_bomba', parseFloat(vbEl.value || 0).toFixed(2));
    if (descEl && descEl.value) fd.set('desconto', parseFloat(descEl.value || 0).toFixed(2));"""

alvo_salvar_edit_novo = """    const vpEl = document.getElementById('edit-abast-valor-pago');
    const ltEl = document.getElementById('edit-abast-litros');
    const vbEl = document.getElementById('edit-abast-valor-bomba');
    const descEl = document.getElementById('edit-abast-desconto');
    const chkEditSplit = document.getElementById('edit-abast-split-toggle');

    const totalPago = parseFloat(vpEl?.value || 0);
    if (vpEl) fd.set('valor_pago', totalPago.toFixed(2));
    if (ltEl) fd.set('litros', parseFloat(ltEl.value || 0).toFixed(3));
    if (vbEl && vbEl.value) fd.set('valor_bomba', parseFloat(vbEl.value || 0).toFixed(2));
    if (descEl && descEl.value) fd.set('desconto', parseFloat(descEl.value || 0).toFixed(2));

    if (chkEditSplit && chkEditSplit.checked) {
      const c1 = document.getElementById('edit-abast-conta-1')?.value || 'Mercado Pago';
      const c2 = document.getElementById('edit-abast-conta-2')?.value || 'Dinheiro / Carteira';
      const v1 = parseFloat(document.getElementById('edit-abast-valor-pago-1')?.value || 0);
      const v2 = parseFloat(document.getElementById('edit-abast-valor-pago-2')?.value || 0);

      if (v1 <= 0 || v2 <= 0) {
        showToast('Atenção', 'Informe valores válidos para ambas as contas.', true);
        btn.disabled = false;
        btn.textContent = 'Salvar Alterações';
        return;
      }
      if (Math.abs((v1 + v2) - totalPago) > 0.01) {
        showToast('Atenção', `A soma (R$ ${(v1+v2).toFixed(2)}) deve ser igual ao total pago (R$ ${totalPago.toFixed(2)}).`, true);
        btn.disabled = false;
        btn.textContent = 'Salvar Alterações';
        return;
      }

      fd.set('split_pagamento', '1');
      fd.set('conta', c1);
      fd.set('conta_2', c2);
      fd.set('valor_pago_1', v1.toFixed(2));
      fd.set('valor_pago_2', v2.toFixed(2));
    } else {
      fd.set('split_pagamento', '0');
      fd.set('conta', document.getElementById('edit-abast-conta')?.value || 'Mercado Pago');
    }"""

if alvo_salvar_edit_antigo in html:
    html = html.replace(alvo_salvar_edit_antigo, alvo_salvar_edit_novo, 1)
    print("7. salvarEdicaoAbastecimento payload atualizado com sucesso!")
else:
    print("ERRO: alvo_salvar_edit_antigo não encontrado.")

# Atualizar linha na tabela após salvarEdicaoAbastecimento
alvo_row_conta_antigo = """                <span class="posto-nome">${ab.posto}</span>
                <span class="text-[10px] px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400">${ab.combustivel}</span>
                <span class="text-[10px] px-1.5 py-0.5 rounded bg-sky-500/10 text-sky-600 dark:text-sky-400 border border-sky-500/20 font-semibold">${ab.conta}</span>"""

alvo_row_conta_novo = """                <span class="posto-nome">${ab.posto}</span>
                <span class="text-[10px] px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400">${ab.combustivel}</span>
                ${(ab.split_pagamento && ab.conta_2) 
                  ? `<span class="text-[10px] px-1.5 py-0.5 rounded bg-sky-500/10 text-sky-600 dark:text-sky-400 border border-sky-500/20 font-semibold" title="Pagamento Dividido">💳 ${ab.conta} (${formatarMoeda(ab.valor_pago_1)}) + ${ab.conta_2} (${formatarMoeda(ab.valor_pago_2)})</span>` 
                  : `<span class="text-[10px] px-1.5 py-0.5 rounded bg-sky-500/10 text-sky-600 dark:text-sky-400 border border-sky-500/20 font-semibold">${ab.conta}</span>`}"""

if alvo_row_conta_antigo in html:
    html = html.replace(alvo_row_conta_antigo, alvo_row_conta_novo, 1)
    print("8. Linha dinâmica da tabela atualizada com sucesso!")
else:
    print("ERRO: alvo_row_conta_antigo não encontrado.")

with open("templates/oikos_drive.html", "w", encoding="utf-8") as f:
    f.write(html.replace("\n", "\r\n"))

print("Todas as alterações em templates/oikos_drive.html foram concluídas!")

