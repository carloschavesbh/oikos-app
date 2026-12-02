# -*- coding: utf-8 -*-
with open("templates/lancamentos.html", "r", encoding="utf-8") as f:
    html = f.read()

html = html.replace("\r\n", "\n")

# 1. Inserir o HTML do Split após o bloco de Conta Bancária
alvo_conta_antigo = """        <!-- Conta Bancária e Situação de Pagamento (2 colunas no desktop) -->
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5 items-center">
          <div>
            <label class="block text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Conta Bancária</label>
            <select name="conta" id="input-conta" required 
                    class="w-full px-3 py-2 bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl text-xs sm:text-sm text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
              <option value="Mercado Pago">Mercado Pago</option>
              <option value="99Pay">99Pay</option>
              <option value="Dinheiro / Carteira">Dinheiro / Carteira</option>
              <option value="Mercado Pago Card">Mercado Pago Card (Crédito)</option>
            </select>
          </div>
          <div class="pt-2 sm:pt-4">
            <label class="flex items-center gap-2 cursor-pointer select-none">
              <input type="checkbox" id="input-pago" name="pago" value="1" checked class="w-4 h-4 accent-emerald-500 rounded">
              <span class="text-xs text-slate-700 dark:text-slate-300 font-semibold">
                Já liquidado / efetivamente pago
              </span>
            </label>
          </div>
        </div>"""

alvo_conta_novo = """        <!-- Conta Bancária e Situação de Pagamento (2 colunas no desktop) -->
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5 items-center">
          <div id="lanc-wrap-conta-unica">
            <label class="block text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Conta Bancária</label>
            <select name="conta" id="input-conta" 
                    class="w-full px-3 py-2 bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl text-xs sm:text-sm text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
              <option value="Mercado Pago">Mercado Pago</option>
              <option value="99Pay">99Pay</option>
              <option value="Dinheiro / Carteira">Dinheiro / Carteira</option>
              <option value="Mercado Pago Card">Mercado Pago Card (Crédito)</option>
            </select>
          </div>
          <div class="pt-2 sm:pt-4">
            <label class="flex items-center gap-2 cursor-pointer select-none">
              <input type="checkbox" id="input-pago" name="pago" value="1" checked class="w-4 h-4 accent-emerald-500 rounded">
              <span class="text-xs text-slate-700 dark:text-slate-300 font-semibold">
                Já liquidado / efetivamente pago
              </span>
            </label>
          </div>
        </div>

        <!-- Bloco Dividir Pagamento em 2 Contas (Split em Despesas) -->
        <div id="lanc-bloco-split-container" class="p-3 bg-slate-50 dark:bg-slate-950/80 border border-slate-200 dark:border-slate-800 rounded-xl space-y-2.5">
          <div class="flex items-center justify-between">
            <label class="flex items-center gap-2 cursor-pointer select-none text-xs font-bold text-slate-700 dark:text-slate-300">
              <input type="checkbox" id="lanc-check-split" name="split_pagamento" value="1" onchange="toggleSplitLancamentoPage()" class="rounded text-emerald-600 focus:ring-emerald-500">
              <span>💳 Dividir despesa em 2 contas</span>
            </label>
            <span class="text-[10px] text-slate-400 font-medium">Ex: Mercado Pago + Dinheiro</span>
          </div>
          <div id="lanc-campos-split" class="hidden space-y-2.5 pt-2 border-t border-slate-200 dark:border-slate-800">
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
              <div>
                <label class="block text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Conta 1 (Principal)</label>
                <select id="lanc-select-split-conta-1" class="w-full px-2.5 py-1.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg text-xs font-semibold text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
                  <option value="Mercado Pago" selected>Mercado Pago</option>
                  <option value="99Pay">99Pay</option>
                  <option value="Dinheiro / Carteira">Dinheiro / Carteira</option>
                </select>
              </div>
              <div>
                <label class="block text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Valor Conta 1 (R$)</label>
                <input type="text" inputmode="numeric" id="lanc-input-split-valor-1" placeholder="R$ 0,00" oninput="aplicarMascaraMoeda(this); calcularSplitLancamentoPageRestante();"
                       class="w-full px-2.5 py-1.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg text-xs font-bold text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
              </div>
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
              <div>
                <label class="block text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Conta 2</label>
                <select id="lanc-select-split-conta-2" class="w-full px-2.5 py-1.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg text-xs font-semibold text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
                  <option value="Dinheiro / Carteira" selected>Dinheiro / Carteira</option>
                  <option value="Mercado Pago">Mercado Pago</option>
                  <option value="99Pay">99Pay</option>
                </select>
              </div>
              <div>
                <label class="block text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Valor Conta 2 (R$)</label>
                <input type="text" inputmode="numeric" id="lanc-input-split-valor-2" placeholder="R$ 0,00" oninput="aplicarMascaraMoeda(this); validarSplitLancamentoPageManual();"
                       class="w-full px-2.5 py-1.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg text-xs font-bold text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
              </div>
            </div>
            <div id="lanc-split-aviso" class="text-[10px] font-semibold text-slate-400">
              Total dividido: R$ 0,00 de R$ 0,00
            </div>
          </div>
        </div>"""

if alvo_conta_antigo in html:
    html = html.replace(alvo_conta_antigo, alvo_conta_novo, 1)
    print("1. HTML Split inserido em templates/lancamentos.html!")
else:
    print("ERRO: alvo_conta_antigo não encontrado.")

# 2. Funções JavaScript em lancamentos.html
js_split_page = """
  function toggleSplitLancamentoPage() {
    const chk = document.getElementById('lanc-check-split');
    const campos = document.getElementById('lanc-campos-split');
    const wrapUnica = document.getElementById('lanc-wrap-conta-unica');
    if (!chk || !campos) return;
    if (chk.checked) {
      campos.classList.remove('hidden');
      if (wrapUnica) wrapUnica.classList.add('hidden');
      calcularSplitLancamentoPageRestante();
    } else {
      campos.classList.add('hidden');
      if (wrapUnica) wrapUnica.classList.remove('hidden');
    }
  }

  function calcularSplitLancamentoPageRestante() {
    const valOriginal = parseValorMonetario(document.getElementById('input-valor')?.value);
    const juros = parseValorMonetario(document.getElementById('input-juros')?.value);
    const desconto = parseValorMonetario(document.getElementById('input-desconto')?.value);
    const total = Math.max(0, valOriginal + juros - desconto);

    const v1El = document.getElementById('lanc-input-split-valor-1');
    const v2El = document.getElementById('lanc-input-split-valor-2');
    const aviso = document.getElementById('lanc-split-aviso');

    let v1 = 0;
    if (v1El && v1El.value) {
      v1 = parseValorMonetario(v1El.value);
    } else if (v1El && total > 0) {
      v1 = Math.round((total * 0.6) * 100) / 100;
      v1El.value = formatarValorMoeda(v1);
    }

    const v2 = Math.max(0, Math.round((total - v1) * 100) / 100);
    if (v2El) {
      v2El.value = formatarValorMoeda(v2);
    }

    if (aviso) {
      const soma = Math.round((v1 + v2) * 100) / 100;
      const ok = Math.abs(soma - total) < 0.01 && total > 0;
      aviso.className = ok ? 'text-[10px] font-bold text-emerald-600 dark:text-emerald-400' : 'text-[10px] font-bold text-rose-500';
      aviso.textContent = `Total dividido: R$ ${v1.toFixed(2).replace('.', ',')} + R$ ${v2.toFixed(2).replace('.', ',')} = R$ ${soma.toFixed(2).replace('.', ',')} de R$ ${total.toFixed(2).replace('.', ',')} ${ok ? '✓' : '(Divergente)'}`;
    }
  }

  function validarSplitLancamentoPageManual() {
    const valOriginal = parseValorMonetario(document.getElementById('input-valor')?.value);
    const juros = parseValorMonetario(document.getElementById('input-juros')?.value);
    const desconto = parseValorMonetario(document.getElementById('input-desconto')?.value);
    const total = Math.max(0, valOriginal + juros - desconto);

    const v1 = parseValorMonetario(document.getElementById('lanc-input-split-valor-1')?.value);
    const v2 = parseValorMonetario(document.getElementById('lanc-input-split-valor-2')?.value);
    const soma = Math.round((v1 + v2) * 100) / 100;
    const aviso = document.getElementById('lanc-split-aviso');

    if (aviso) {
      const ok = Math.abs(soma - total) < 0.01 && total > 0;
      aviso.className = ok ? 'text-[10px] font-bold text-emerald-600 dark:text-emerald-400' : 'text-[10px] font-bold text-rose-500';
      aviso.textContent = `Total dividido: R$ ${v1.toFixed(2).replace('.', ',')} + R$ ${v2.toFixed(2).replace('.', ',')} = R$ ${soma.toFixed(2).replace('.', ',')} de R$ ${total.toFixed(2).replace('.', ',')} ${ok ? '✓' : '(Divergente)'}`;
    }
  }
"""

alvo_salvar_antigo = "  async function salvarLancamento(event) {"
if alvo_salvar_antigo in html:
    html = html.replace(alvo_salvar_antigo, js_split_page + "\n  async function salvarLancamento(event) {", 1)
    print("2. Funções JS inseridas em lancamentos.html!")
else:
    print("ERRO: alvo_salvar_antigo não encontrado.")

# 3. Atualizar payload de salvarLancamento
alvo_payload_antigo = """    formData.set('valor', valFinal.toFixed(2));
    formData.set('juros', juros.toFixed(2));
    formData.set('desconto', desconto.toFixed(2));
    formData.set('motivo_ajuste', motivoAjuste);"""

alvo_payload_novo = """    formData.set('valor', valFinal.toFixed(2));
    formData.set('juros', juros.toFixed(2));
    formData.set('desconto', desconto.toFixed(2));
    formData.set('motivo_ajuste', motivoAjuste);

    const chkPageSplit = document.getElementById('lanc-check-split');
    const tipoVal = document.getElementById('input-tipo')?.value || 'despesa';
    if (!idEdicao && tipoVal === 'despesa' && chkPageSplit && chkPageSplit.checked) {
      const c1 = document.getElementById('lanc-select-split-conta-1')?.value || 'Mercado Pago';
      const c2 = document.getElementById('lanc-select-split-conta-2')?.value || 'Dinheiro / Carteira';
      const v1 = parseValorMonetario(document.getElementById('lanc-input-split-valor-1')?.value);
      const v2 = parseValorMonetario(document.getElementById('lanc-input-split-valor-2')?.value);

      if (v1 <= 0 || v2 <= 0) {
        showToast('Atenção', 'Informe valores válidos para ambas as contas no split.', true);
        btn.disabled = false;
        btn.textContent = 'Salvar Lançamento';
        return;
      }
      if (Math.abs((v1 + v2) - valFinal) > 0.01) {
        showToast('Atenção', `A soma das contas (R$ ${(v1+v2).toFixed(2)}) deve ser igual ao total (R$ ${valFinal.toFixed(2)}).`, true);
        btn.disabled = false;
        btn.textContent = 'Salvar Lançamento';
        return;
      }

      formData.set('split_pagamento', '1');
      formData.set('conta', c1);
      formData.set('conta_2', c2);
      formData.set('valor_1', v1.toFixed(2));
      formData.set('valor_2', v2.toFixed(2));
    } else {
      formData.set('split_pagamento', '0');
    }"""

if alvo_payload_antigo in html:
    html = html.replace(alvo_payload_antigo, alvo_payload_novo, 1)
    print("3. Payload salvarLancamento atualizado!")
else:
    print("ERRO: alvo_payload_antigo não encontrado.")

with open("templates/lancamentos.html", "w", encoding="utf-8") as f:
    f.write(html.replace("\n", "\r\n"))

print("Todas as alterações em templates/lancamentos.html foram concluídas!")

