# -*- coding: utf-8 -*-
"""
Aplica suporte a split de despesas no modal global em templates/base.html
"""
with open("templates/base.html", "r", encoding="utf-8") as f:
    html = f.read()

html = html.replace("\r\n", "\n")

# 1. Atualizar popularSelectsContasGlobal para preencher os selects de split
alvo_pop_contas_antigo = """      const selConta = document.getElementById('global-select-conta');
      const selOrig = document.getElementById('global-select-origem');
      const selDest = document.getElementById('global-select-destino');"""

alvo_pop_contas_novo = """      const selConta = document.getElementById('global-select-conta');
      const selOrig = document.getElementById('global-select-origem');
      const selDest = document.getElementById('global-select-destino');
      const selSplit1 = document.getElementById('global-select-split-conta-1');
      const selSplit2 = document.getElementById('global-select-split-conta-2');"""

if alvo_pop_contas_antigo in html:
    html = html.replace(alvo_pop_contas_antigo, alvo_pop_contas_novo, 1)
    print("1. popularSelectsContasGlobal vars atualizadas!")
else:
    print("ERRO: alvo_pop_contas_antigo não encontrado.")

alvo_pop_contas_apply_antigo = """      if (selDest) {
        const valAnterior = selDest.value;
        selDest.innerHTML = dadosContas.map((c, i) => {
          const texto = formatarTextoOpcaoConta(c);
          return `<option value="${c.id}" ${i === 1 ? 'selected' : ''}>${texto}</option>`;
        }).join('');
        if (valAnterior && Array.from(selDest.options).some(o => o.value === String(valAnterior))) {
          selDest.value = valAnterior;
        }
      }"""

alvo_pop_contas_apply_novo = """      if (selDest) {
        const valAnterior = selDest.value;
        selDest.innerHTML = dadosContas.map((c, i) => {
          const texto = formatarTextoOpcaoConta(c);
          return `<option value="${c.id}" ${i === 1 ? 'selected' : ''}>${texto}</option>`;
        }).join('');
        if (valAnterior && Array.from(selDest.options).some(o => o.value === String(valAnterior))) {
          selDest.value = valAnterior;
        }
      }
      if (selSplit1) {
        const valAnt = selSplit1.value;
        selSplit1.innerHTML = optionsHtml;
        if (valAnt && Array.from(selSplit1.options).some(o => o.value === String(valAnt))) {
          selSplit1.value = valAnt;
        }
      }
      if (selSplit2) {
        const valAnt = selSplit2.value;
        selSplit2.innerHTML = dadosContas.map((c, i) => {
          const texto = formatarTextoOpcaoConta(c);
          return `<option value="${c.id}" ${i === 1 ? 'selected' : ''}>${texto}</option>`;
        }).join('');
        if (valAnt && Array.from(selSplit2.options).some(o => o.value === String(valAnt))) {
          selSplit2.value = valAnt;
        }
      }"""

if alvo_pop_contas_apply_antigo in html:
    html = html.replace(alvo_pop_contas_apply_antigo, alvo_pop_contas_apply_novo, 1)
    print("2. popularSelectsContasGlobal preenchimento atualizado!")
else:
    print("ERRO: alvo_pop_contas_apply_antigo não encontrado.")

# 2. Funções JavaScript para Split Global
js_split_global = """
    function toggleSplitGlobalLancamento() {
      const chk = document.getElementById('global-check-split');
      const campos = document.getElementById('global-campos-split');
      const blocoPadraoConta = document.getElementById('global-wrap-conta-unica');
      if (!chk || !campos) return;
      if (chk.checked) {
        campos.classList.remove('hidden');
        if (blocoPadraoConta) blocoPadraoConta.classList.add('hidden');
        calcularSplitGlobalRestante();
      } else {
        campos.classList.add('hidden');
        if (blocoPadraoConta) blocoPadraoConta.classList.remove('hidden');
      }
    }

    function calcularSplitGlobalRestante() {
      const valStr = document.getElementById('global-input-valor')?.value || '0';
      const total = parseFloat(valStr.replace(/\\./g, '').replace(',', '.')) || 0;
      const v1El = document.getElementById('global-input-split-valor-1');
      const v2El = document.getElementById('global-input-split-valor-2');
      const aviso = document.getElementById('global-split-aviso');

      let v1 = 0;
      if (v1El && v1El.value) {
        v1 = parseFloat(v1El.value.replace(/\\./g, '').replace(',', '.')) || 0;
      } else if (v1El && total > 0) {
        v1 = Math.round((total * 0.6) * 100) / 100;
        v1El.value = v1.toFixed(2).replace('.', ',');
        aplicarMascaraMoedaGlobal(v1El);
      }

      const v2 = Math.max(0, Math.round((total - v1) * 100) / 100);
      if (v2El) {
        v2El.value = v2.toFixed(2).replace('.', ',');
        aplicarMascaraMoedaGlobal(v2El);
      }

      if (aviso) {
        const soma = Math.round((v1 + v2) * 100) / 100;
        const ok = Math.abs(soma - total) < 0.01 && total > 0;
        aviso.className = ok ? 'text-[10px] font-bold text-emerald-600 dark:text-emerald-400' : 'text-[10px] font-bold text-rose-500';
        aviso.textContent = `Total dividido: R$ ${soma.toFixed(2).replace('.', ',')} de R$ ${total.toFixed(2).replace('.', ',')} ${ok ? '✓' : '(Divergente)'}`;
      }
    }

    function validarSplitGlobalManual() {
      const valStr = document.getElementById('global-input-valor')?.value || '0';
      const total = parseFloat(valStr.replace(/\\./g, '').replace(',', '.')) || 0;
      const v1Str = document.getElementById('global-input-split-valor-1')?.value || '0';
      const v2Str = document.getElementById('global-input-split-valor-2')?.value || '0';
      const v1 = parseFloat(v1Str.replace(/\\./g, '').replace(',', '.')) || 0;
      const v2 = parseFloat(v2Str.replace(/\\./g, '').replace(',', '.')) || 0;
      const soma = Math.round((v1 + v2) * 100) / 100;
      const aviso = document.getElementById('global-split-aviso');
      if (aviso) {
        const ok = Math.abs(soma - total) < 0.01 && total > 0;
        aviso.className = ok ? 'text-[10px] font-bold text-emerald-600 dark:text-emerald-400' : 'text-[10px] font-bold text-rose-500';
        aviso.textContent = `Total dividido: R$ ${soma.toFixed(2).replace('.', ',')} de R$ ${total.toFixed(2).replace('.', ',')} ${ok ? '✓' : '(Divergente)'}`;
      }
    }
"""

alvo_antes_mudar_aba = "    function mudarAbaModalGlobal(aba) {"
if alvo_antes_mudar_aba in html:
    html = html.replace(alvo_antes_mudar_aba, js_split_global + "\n    function mudarAbaModalGlobal(aba) {", 1)
    print("3. Funções JS de Split Global inseridas!")
else:
    print("ERRO: alvo_antes_mudar_aba não encontrado.")

# 3. Controlar visibilidade do container de split em mudarAbaModalGlobal
alvo_mudar_aba_antigo = """      abaAtualGlobal = aba;
      const icone = document.getElementById('global-modal-icone');
      const titulo = document.getElementById('global-modal-titulo');"""

alvo_mudar_aba_novo = """      abaAtualGlobal = aba;
      const icone = document.getElementById('global-modal-icone');
      const titulo = document.getElementById('global-modal-titulo');
      const blocoSplitContainer = document.getElementById('global-bloco-split-container');
      if (blocoSplitContainer) {
        if (aba === 'despesa') {
          blocoSplitContainer.classList.remove('hidden');
        } else {
          blocoSplitContainer.classList.add('hidden');
          const chk = document.getElementById('global-check-split');
          if (chk) { chk.checked = false; toggleSplitGlobalLancamento(); }
        }
      }"""

if alvo_mudar_aba_antigo in html:
    html = html.replace(alvo_mudar_aba_antigo, alvo_mudar_aba_novo, 1)
    print("4. Visibilidade do split em mudarAbaModalGlobal atualizada!")
else:
    print("ERRO: alvo_mudar_aba_antigo não encontrado.")

# 4. Inserção do HTML do Split no Formulário
alvo_bloco_padrao_antigo = """        <!-- 3. CAMPOS ESPECÍFICOS DE DESPESA / RECEITA -->
        <div id="bloco-campos-padrao" class="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <div>
            <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Categoria*</label>
            <select id="global-select-categoria" class="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-xs sm:text-sm focus:ring-2 focus:ring-emerald-500 focus:outline-none">
              <!-- Populado dinamicamente -->
            </select>
          </div>
          <div>
            <label id="global-label-conta" class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Conta / Forma*</label>
            <select id="global-select-conta" onchange="verificarContaCartaoGlobal()" class="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-xs sm:text-sm focus:ring-2 focus:ring-emerald-500 focus:outline-none">
              <!-- Populado dinamicamente -->
            </select>
          </div>
        </div>"""

alvo_bloco_padrao_novo = """        <!-- 3. CAMPOS ESPECÍFICOS DE DESPESA / RECEITA -->
        <div id="bloco-campos-padrao" class="space-y-3">
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Categoria*</label>
              <select id="global-select-categoria" class="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-xs sm:text-sm focus:ring-2 focus:ring-emerald-500 focus:outline-none">
                <!-- Populado dinamicamente -->
              </select>
            </div>
            <div id="global-wrap-conta-unica">
              <label id="global-label-conta" class="block text-xs font-bold text-slate-700 dark:text-slate-300 mb-1">Conta / Forma*</label>
              <select id="global-select-conta" onchange="verificarContaCartaoGlobal()" class="w-full px-3 py-2.5 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-xs sm:text-sm focus:ring-2 focus:ring-emerald-500 focus:outline-none">
                <!-- Populado dinamicamente -->
              </select>
            </div>
          </div>

          <!-- Bloco Dividir Pagamento em 2 Contas (Split em Despesas) -->
          <div id="global-bloco-split-container" class="p-3 bg-slate-50 dark:bg-slate-950/80 border border-slate-200 dark:border-slate-800 rounded-2xl space-y-2.5">
            <div class="flex items-center justify-between">
              <label class="flex items-center gap-2 cursor-pointer select-none text-xs font-bold text-slate-700 dark:text-slate-300">
                <input type="checkbox" id="global-check-split" onchange="toggleSplitGlobalLancamento()" class="rounded text-emerald-600 focus:ring-emerald-500">
                <span>💳 Dividir despesa em 2 contas</span>
              </label>
              <span class="text-[10px] text-slate-400 font-medium">Ex: Mercado Pago + Dinheiro</span>
            </div>
            <div id="global-campos-split" class="hidden space-y-2.5 pt-2 border-t border-slate-200 dark:border-slate-800">
              <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                <div>
                  <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 mb-1">Conta 1 (Principal)</label>
                  <select id="global-select-split-conta-1" class="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-xs sm:text-sm focus:ring-2 focus:ring-emerald-500 focus:outline-none">
                  </select>
                </div>
                <div>
                  <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 mb-1">Valor Conta 1 (R$)</label>
                  <input type="text" id="global-input-split-valor-1" placeholder="0,00" oninput="aplicarMascaraMoedaGlobal(this); calcularSplitGlobalRestante();"
                         class="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white font-bold text-xs sm:text-sm focus:ring-2 focus:ring-emerald-500 focus:outline-none">
                </div>
              </div>
              <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                <div>
                  <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 mb-1">Conta 2</label>
                  <select id="global-select-split-conta-2" class="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white text-xs sm:text-sm focus:ring-2 focus:ring-emerald-500 focus:outline-none">
                  </select>
                </div>
                <div>
                  <label class="block text-[11px] font-bold text-slate-600 dark:text-slate-400 mb-1">Valor Conta 2 (R$)</label>
                  <input type="text" id="global-input-split-valor-2" placeholder="0,00" oninput="aplicarMascaraMoedaGlobal(this); validarSplitGlobalManual();"
                         class="w-full px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-900 dark:text-white font-bold text-xs sm:text-sm focus:ring-2 focus:ring-emerald-500 focus:outline-none">
                </div>
              </div>
              <div id="global-split-aviso" class="text-[10px] font-bold text-slate-400">
                Total dividido: R$ 0,00 de R$ 0,00
              </div>
            </div>
          </div>
        </div>"""

if alvo_bloco_padrao_antigo in html:
    html = html.replace(alvo_bloco_padrao_antigo, alvo_bloco_padrao_novo, 1)
    print("5. Bloco HTML de Split inserido com sucesso!")
else:
    print("ERRO: alvo_bloco_padrao_antigo não encontrado.")

# 5. Tratamento de Split no envio submeterTransacaoGlobal
alvo_submeter_antigo = """          const cat = document.getElementById('global-select-categoria').value;
          const conta = document.getElementById('global-select-conta').value;
          const pago = document.getElementById('global-check-pago').checked ? 1 : 0;

          const fd = new FormData();
          fd.append('data', data);
          fd.append('tipo', tipo);
          fd.append('valor', valor);
          fd.append('descricao', desc);
          fd.append('categoria', cat);
          fd.append('conta', conta);
          fd.append('pago', pago);"""

alvo_submeter_novo = """          const cat = document.getElementById('global-select-categoria').value;
          const conta = document.getElementById('global-select-conta').value;
          const pago = document.getElementById('global-check-pago').checked ? 1 : 0;
          const chkSplit = document.getElementById('global-check-split');

          const fd = new FormData();
          fd.append('data', data);
          fd.append('tipo', tipo);
          fd.append('valor', valor);
          fd.append('descricao', desc);
          fd.append('categoria', cat);
          fd.append('pago', pago);

          if (tipo === 'despesa' && chkSplit && chkSplit.checked) {
            const c1 = document.getElementById('global-select-split-conta-1')?.value || '1';
            const c2 = document.getElementById('global-select-split-conta-2')?.value || '2';
            const v1Str = document.getElementById('global-input-split-valor-1')?.value || '0';
            const v2Str = document.getElementById('global-input-split-valor-2')?.value || '0';
            const v1 = parseFloat(v1Str.replace(/\\./g, '').replace(',', '.')) || 0;
            const v2 = parseFloat(v2Str.replace(/\\./g, '').replace(',', '.')) || 0;

            if (v1 <= 0 || v2 <= 0) {
              showToast('Atenção', 'Informe valores válidos para ambas as contas no pagamento dividido.', true);
              btn.disabled = false;
              btn.textContent = 'Salvar Transação';
              return;
            }
            if (Math.abs((v1 + v2) - valor) > 0.01) {
              showToast('Atenção', `A soma (R$ ${(v1+v2).toFixed(2)}) deve ser igual ao valor total da despesa (R$ ${valor.toFixed(2)}).`, true);
              btn.disabled = false;
              btn.textContent = 'Salvar Transação';
              return;
            }

            fd.append('split_pagamento', '1');
            fd.append('conta', c1);
            fd.append('conta_2', c2);
            fd.append('valor_1', v1.toFixed(2));
            fd.append('valor_2', v2.toFixed(2));
          } else {
            fd.append('split_pagamento', '0');
            fd.append('conta', conta);
          }"""

if alvo_submeter_antigo in html:
    html = html.replace(alvo_submeter_antigo, alvo_submeter_novo, 1)
    print("6. submeterTransacaoGlobal payload atualizado com sucesso!")
else:
    print("ERRO: alvo_submeter_antigo não encontrado.")

with open("templates/base.html", "w", encoding="utf-8") as f:
    f.write(html.replace("\n", "\r\n"))

print("Todas as alterações em templates/base.html foram concluídas!")

