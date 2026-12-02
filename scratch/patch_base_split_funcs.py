# -*- coding: utf-8 -*-
with open("templates/base.html", "r", encoding="utf-8") as f:
    html = f.read()

html = html.replace("\r\n", "\n")

js_split_funcs = """    function toggleSplitGlobalLancamento() {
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

alvo_antigo = """    function mudarAbaModalGlobal(tipo) {
      abaAtualGlobal = tipo;
      document.getElementById('global-input-tipo').value = tipo;"""

alvo_novo = js_split_funcs + """    function mudarAbaModalGlobal(tipo) {
      abaAtualGlobal = tipo;
      document.getElementById('global-input-tipo').value = tipo;

      const blocoSplitContainer = document.getElementById('global-bloco-split-container');
      if (blocoSplitContainer) {
        if (tipo === 'despesa') {
          blocoSplitContainer.classList.remove('hidden');
        } else {
          blocoSplitContainer.classList.add('hidden');
          const chk = document.getElementById('global-check-split');
          if (chk) { chk.checked = false; toggleSplitGlobalLancamento(); }
        }
      }"""

if alvo_antigo in html:
    html = html.replace(alvo_antigo, alvo_novo, 1)
    print("Funções e controle de aba inseridos em base.html com sucesso!")
else:
    print("ERRO: alvo_antigo não encontrado.")

with open("templates/base.html", "w", encoding="utf-8") as f:
    f.write(html.replace("\n", "\r\n"))

