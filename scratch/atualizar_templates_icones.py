# Atualização dos templates para separar ícone do nome da conta
import os

base_path = "templates/base.html"
with open(base_path, "r", encoding="utf-8") as f:
    base_content = f.read()

# 1. Ajuste nos selects de contas do Modal Global
antigo_selects = """        if (selConta && dados.contas) {
          selConta.innerHTML = dados.contas.map(c => `<option value="${c.nome}">${c.icone} ${c.nome}</option>`).join('');
        }
        if (selOrig && dados.contas) {
          selOrig.innerHTML = dados.contas.map(c => `<option value="${c.id}">${c.icone} ${c.nome}</option>`).join('');
        }
        if (selDest && dados.contas) {
          selDest.innerHTML = dados.contas.map((c, i) => `<option value="${c.id}" ${i === 1 ? 'selected' : ''}>${c.icone} ${c.nome}</option>`).join('');
        }"""

novo_selects = """        if (selConta && dados.contas) {
          selConta.innerHTML = dados.contas.map(c => `<option value="${c.id}">${c.nome}</option>`).join('');
        }
        if (selOrig && dados.contas) {
          selOrig.innerHTML = dados.contas.map(c => `<option value="${c.id}">${c.nome}</option>`).join('');
        }
        if (selDest && dados.contas) {
          selDest.innerHTML = dados.contas.map((c, i) => `<option value="${c.id}" ${i === 1 ? 'selected' : ''}>${c.nome}</option>`).join('');
        }"""

# Normaliza para quebra de linha do arquivo
if "\r\n" in base_content:
    antigo_selects = antigo_selects.replace("\n", "\r\n")
    novo_selects = novo_selects.replace("\n", "\r\n")

assert antigo_selects in base_content, "Trecho antigo de selects não encontrado em base.html"
base_content = base_content.replace(antigo_selects, novo_selects, 1)

# 2. Ajuste na renderização de itens de recorrências globais com <img> e fallback seguro
antigo_render = """      container.innerHTML = listaRecorrenciasCacheGlobal.map(r => {
        const fmtVal = Number(r.valor || 0).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
        const venc = r.proximo_vencimento || 'Mensal';
        const qtd = r.qtd_futuras ? `${r.qtd_futuras} ocorrências` : 'Ativa';
        const descEsc = (r.descricao || '').replace(/'/g, "\\'");
        const catEsc = (r.categoria || 'Moradia/Contas').replace(/'/g, "\\'");
        const diaNum = venc.includes('-') ? parseInt(venc.split('-')[2], 10) : 10;
        return `
          <div class="flex items-center justify-between p-2 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-xs hover:border-emerald-500/50 transition">
            <div class="flex items-center gap-2 min-w-0">
              <span class="text-sm shrink-0">🔁</span>
              <div class="truncate">
                <div class="font-bold text-slate-900 dark:text-white truncate">${r.descricao}</div>
                <div class="text-[10px] text-slate-500 truncate">${r.categoria} • ${venc} • ${qtd}</div>
              </div>
            </div>
            <div class="flex items-center gap-2 shrink-0 ml-2">
              <span class="font-black text-rose-500 text-xs">${fmtVal}</span>
              <button type="button" onclick="preencherRecorrenciaGlobal('${descEsc}', '${catEsc}', ${r.valor}, ${diaNum})"
                      class="px-2 py-1 rounded-lg bg-emerald-500/10 hover:bg-emerald-500 text-emerald-600 hover:text-white text-[10px] font-bold transition cursor-pointer"
                      title="Preencher dados no formulário">
                Usar
              </button>
            </div>
          </div>
        `;
      }).join('');"""

novo_render = """      container.innerHTML = listaRecorrenciasCacheGlobal.map(r => {
        const fmtVal = Number(r.valor || 0).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
        const venc = r.proximo_vencimento || 'Mensal';
        const qtd = r.qtd_futuras ? `${r.qtd_futuras} ocorrências` : 'Ativa';
        const descEsc = (r.descricao || '').replace(/'/g, "\\'");
        const catEsc = (r.categoria || 'Moradia/Contas').replace(/'/g, "\\'");
        const contaEsc = (r.conta || '').replace(/'/g, "\\'");
        const diaNum = venc.includes('-') ? parseInt(venc.split('-')[2], 10) : 10;
        const iconeSvg = r.icone_arquivo || 'banco_default.svg';
        return `
          <div class="flex items-center justify-between p-2 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 text-xs hover:border-emerald-500/50 transition">
            <div class="flex items-center gap-2 min-w-0">
              <img src="/static/img/bancos/${iconeSvg}" onerror="this.onerror=null; this.src='/static/img/bancos/banco_default.svg'" class="w-4 h-4 object-contain inline-block shrink-0" alt="" />
              <div class="truncate">
                <div class="font-bold text-slate-900 dark:text-white truncate">${r.descricao}</div>
                <div class="text-[10px] text-slate-500 truncate">${r.categoria} • ${venc} • ${qtd}</div>
              </div>
            </div>
            <div class="flex items-center gap-2 shrink-0 ml-2">
              <span class="font-black text-rose-500 text-xs">${fmtVal}</span>
              <button type="button" onclick="preencherRecorrenciaGlobal('${descEsc}', '${catEsc}', ${r.valor}, ${diaNum}, '${contaEsc}')"
                      class="px-2 py-1 rounded-lg bg-emerald-500/10 hover:bg-emerald-500 text-emerald-600 hover:text-white text-[10px] font-bold transition cursor-pointer"
                      title="Preencher dados no formulário">
                Usar
              </button>
            </div>
          </div>
        `;
      }).join('');"""

if "\r\n" in base_content:
    antigo_render = antigo_render.replace("\n", "\r\n")
    novo_render = novo_render.replace("\n", "\r\n")

assert antigo_render in base_content, "Trecho antigo de renderizarListaRecorrenciasGlobal não encontrado em base.html"
base_content = base_content.replace(antigo_render, novo_render, 1)

# 3. Ajuste em preencherRecorrenciaGlobal para preencher também a conta
antigo_preencher = """    function preencherRecorrenciaGlobal(desc, cat, valor, dia) {"""
novo_preencher = """    function preencherRecorrenciaGlobal(desc, cat, valor, dia, conta = '') {
      if (conta) {
        const selConta = document.getElementById('global-select-conta');
        if (selConta) {
          for (let opt of selConta.options) {
            if (opt.textContent.trim().toLowerCase() === conta.trim().toLowerCase() || opt.value === String(conta)) {
              selConta.value = opt.value;
              break;
            }
          }
        }
      }"""

if "\r\n" in base_content:
    antigo_preencher = antigo_preencher.replace("\n", "\r\n")
    novo_preencher = novo_preencher.replace("\n", "\r\n")

assert antigo_preencher in base_content, "Trecho antigo de preencherRecorrenciaGlobal não encontrado em base.html"
base_content = base_content.replace(antigo_preencher, novo_preencher, 1)

with open(base_path, "w", encoding="utf-8") as f:
    f.write(base_content)
print("base.html atualizado com sucesso!")

# 4. Ajuste em index.html (modal de baixa rápida)
index_path = "templates/index.html"
with open(index_path, "r", encoding="utf-8") as f:
    index_content = f.read()

antigo_baixa = """          {% for c in d.contas %}
          <option value="{{ c.nome }}" {% if 'mercado' in c.nome.lower() %}selected{% endif %}>
            {{ c.icone }} {{ c.nome }} ({{ c.saldo_atual | moeda }})
          </option>
          {% endfor %}"""

novo_baixa = """          {% for c in d.contas %}
          <option value="{{ c.nome }}" {% if 'mercado' in c.nome.lower() %}selected{% endif %}>
            {{ c.nome }} ({{ c.saldo_atual | moeda }})
          </option>
          {% endfor %}"""

if "\r\n" in index_content:
    antigo_baixa = antigo_baixa.replace("\n", "\r\n")
    novo_baixa = novo_baixa.replace("\n", "\r\n")

assert antigo_baixa in index_content, "Trecho antigo de modal-baixa-conta não encontrado em index.html"
index_content = index_content.replace(antigo_baixa, novo_baixa, 1)

with open(index_path, "w", encoding="utf-8") as f:
    f.write(index_content)
print("index.html atualizado com sucesso!")

