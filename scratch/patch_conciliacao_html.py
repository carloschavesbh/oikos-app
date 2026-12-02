with open('templates/conciliacao.html', 'rb') as f:
    raw = f.read()

content = raw.decode('utf-8').replace('\r\n', '\n')

target_bloco = """    previa.itens.forEach((it, idx) => {
        const tr = document.createElement('tr');
        tr.className = 'hover:bg-slate-50/60 dark:hover:bg-slate-800/40 transition item-row';
        tr.dataset.acao = it.acao_sugerida;
        tr.dataset.idx = idx;

        const badgeTipo = it.tipo === 'receita'
            ? '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/15 text-emerald-600 dark:text-emerald-400">Crédito</span>'
            : '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-rose-500/15 text-rose-600 dark:text-rose-400">Débito</span>';

        const corValor = it.tipo === 'receita' ? 'text-emerald-600 dark:text-emerald-400' : 'text-slate-800 dark:text-slate-200';

        tr.innerHTML = `
            <td class="py-2.5 px-3 text-slate-400 font-mono text-[11px]">${it.linha_num}</td>
            <td class="py-2.5 px-3 font-medium text-slate-700 dark:text-slate-300">${it.data}</td>
            <td class="py-2.5 px-3 text-slate-900 dark:text-white font-semibold">
                <div>${it.descricao}</div>
                ${it.ref_id ? `<div class="text-[10px] text-slate-400 font-mono">Ref: ${it.ref_id}</div>` : ''}
            </td>
            <td class="py-2.5 px-3 text-right font-black ${corValor}">
                ${formatarMoeda(it.valor)}
                <div class="mt-0.5">${badgeTipo}</div>
            </td>
            <td class="py-2.5 px-3">
                <span class="px-2 py-0.5 rounded text-[11px] font-bold ${
                    it.acao_sugerida === 'vincular' ? 'bg-blue-500/15 text-blue-600 dark:text-blue-400' :
                    it.acao_sugerida === 'transferencia' ? 'bg-purple-500/15 text-purple-600 dark:text-purple-400' :
                    'bg-emerald-500/15 text-emerald-600 dark:text-emerald-400'
                }">
                    ${it.acao_sugerida.toUpperCase()}
                </span>
            </td>
            <td class="py-2.5 px-3">
                <select class="select-acao w-full px-2 py-1.5 rounded-lg bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-700 text-xs text-slate-800 dark:text-slate-200 font-medium" onchange="alterarAcaoItem(${idx}, this.value)">
                    <option value="vincular" ${it.acao_sugerida === 'vincular' ? 'selected' : ''}>Vincular a Existente</option>
                    <option value="novo" ${it.acao_sugerida === 'novo' ? 'selected' : ''}>Nova Movimentação</option>
                    <option value="transferencia" ${it.acao_sugerida === 'transferencia' ? 'selected' : ''}>Transferência Interna</option>
                    <option value="ignorar" ${it.acao_sugerida === 'ignorar' ? 'selected' : ''}>Ignorar Lançamento</option>
                    <option value="pendente" ${it.acao_sugerida === 'pendente' ? 'selected' : ''}>Deixar Pendente</option>
                </select>
            </td>
            <td class="py-2.5 px-3 text-[11px] text-slate-500 dark:text-slate-400">
                ${it.match_detalhe ? `<span class="text-blue-600 dark:text-blue-400 font-semibold">${it.match_detalhe}</span>` : ''}
                ${it.tipo_alerta === 'drive_99' ? '<span class="text-amber-600 dark:text-amber-400 font-semibold">Receita 99 / Drive (Carlos)</span>' : ''}
                ${it.tipo_alerta === 'transferencia_interna' ? '<span class="text-purple-600 dark:text-purple-400 font-semibold">Reserva / Transferência entre Contas</span>' : ''}
                <div class="text-[10px] text-slate-400 mt-0.5">Cat: ${it.categoria_sugerida} / ${it.subcategoria_sugerida}</div>
            </td>
        `;
        tbody.appendChild(tr);
    });
}

function alterarAcaoItem(idx, novaAcao) {
    if (dadosPreviaGlobal && dadosPreviaGlobal.itens[idx]) {
        dadosPreviaGlobal.itens[idx].acao_sugerida = novaAcao;
    }
}"""

novo_bloco = """    previa.itens.forEach((it, idx) => {
        const tr = document.createElement('tr');
        tr.className = 'hover:bg-slate-50/60 dark:hover:bg-slate-800/40 transition item-row';
        tr.dataset.acao = it.acao_sugerida;
        tr.dataset.idx = idx;

        const badgeTipo = it.tipo === 'receita'
            ? '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-500/15 text-emerald-600 dark:text-emerald-400">Crédito</span>'
            : '<span class="px-2 py-0.5 rounded text-[10px] font-bold bg-rose-500/15 text-rose-600 dark:text-rose-400">Débito</span>';

        const corValor = it.tipo === 'receita' ? 'text-emerald-600 dark:text-emerald-400' : 'text-slate-800 dark:text-slate-200';
        const descExibir = it.descricao_editada !== undefined ? it.descricao_editada : it.descricao;

        tr.innerHTML = `
            <td class="py-2.5 px-3 text-slate-400 font-mono text-[11px]">${it.linha_num}</td>
            <td class="py-2.5 px-3 font-medium text-slate-700 dark:text-slate-300 text-xs">${it.data}</td>
            <td class="py-2 px-3 text-slate-900 dark:text-white font-medium min-w-[260px]">
                <div class="relative flex items-center gap-1.5 group">
                    <input type="text"
                           id="input-desc-${idx}"
                           value="${escapeHtml(descExibir)}"
                           placeholder="Descrição da transação..."
                           title="Editar descrição antes de importar"
                           oninput="atualizarDescricaoItem(${idx}, this.value)"
                           onchange="atualizarDescricaoItem(${idx}, this.value)"
                           class="w-full bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-700 hover:border-slate-400 dark:hover:border-slate-600 focus:border-emerald-500 dark:focus:border-emerald-400 focus:bg-white dark:focus:bg-slate-950 rounded-lg px-2.5 py-1.5 text-xs text-slate-900 dark:text-white font-semibold transition shadow-2xs focus:outline-none focus:ring-1 focus:ring-emerald-500">
                    <span class="text-slate-400 group-hover:text-slate-600 dark:group-hover:text-slate-300 text-xs select-none" title="Descrição editável">✏️</span>
                </div>
                <div class="mt-1 flex flex-wrap items-center gap-x-2 gap-y-0.5 text-[10px] text-slate-400 font-mono">
                    <span class="truncate max-w-[260px]" title="Descrição original no extrato: ${escapeHtml(it.descricao)}">Orig: ${escapeHtml(it.descricao)}</span>
                    ${it.ref_id ? `<span>• Ref: ${it.ref_id}</span>` : ''}
                </div>
            </td>
            <td class="py-2.5 px-3 text-right font-black ${corValor}">
                ${formatarMoeda(it.valor)}
                <div class="mt-0.5">${badgeTipo}</div>
            </td>
            <td class="py-2.5 px-3">
                <span id="badge-acao-${idx}" class="px-2 py-0.5 rounded text-[11px] font-bold ${
                    it.acao_sugerida === 'vincular' ? 'bg-blue-500/15 text-blue-600 dark:text-blue-400' :
                    it.acao_sugerida === 'transferencia' ? 'bg-purple-500/15 text-purple-600 dark:text-purple-400' :
                    it.acao_sugerida === 'ignorar' ? 'bg-slate-500/15 text-slate-600 dark:text-slate-400' :
                    'bg-emerald-500/15 text-emerald-600 dark:text-emerald-400'
                }">
                    ${it.acao_sugerida.toUpperCase()}
                </span>
            </td>
            <td class="py-2.5 px-3">
                <select class="select-acao w-full px-2 py-1.5 rounded-lg bg-slate-100 dark:bg-slate-800 border border-slate-300 dark:border-slate-700 text-xs text-slate-800 dark:text-slate-200 font-semibold cursor-pointer" onchange="alterarAcaoItem(${idx}, this.value)">
                    <option value="vincular" ${it.acao_sugerida === 'vincular' ? 'selected' : ''}>Vincular a Existente</option>
                    <option value="novo" ${it.acao_sugerida === 'novo' ? 'selected' : ''}>Nova Movimentação</option>
                    <option value="transferencia" ${it.acao_sugerida === 'transferencia' ? 'selected' : ''}>Transferência Interna</option>
                    <option value="ignorar" ${it.acao_sugerida === 'ignorar' ? 'selected' : ''}>Ignorar Lançamento</option>
                    <option value="pendente" ${it.acao_sugerida === 'pendente' ? 'selected' : ''}>Deixar Pendente</option>
                </select>
            </td>
            <td class="py-2.5 px-3 text-[11px] text-slate-500 dark:text-slate-400" id="detalhe-match-${idx}">
                ${renderizarDetalheMatch(it, idx)}
            </td>
        `;
        tbody.appendChild(tr);
    });
}

function escapeHtml(str) {
    if (!str) return '';
    return String(str)
        .replace(/&/g, '&amp;')
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;')
        .replace(/'/g, '&#039;');
}

function atualizarDescricaoItem(idx, novaDesc) {
    if (dadosPreviaGlobal && dadosPreviaGlobal.itens[idx]) {
        dadosPreviaGlobal.itens[idx].descricao_editada = novaDesc.trim();
    }
}

function renderizarDetalheMatch(it, idx) {
    let html = '';
    
    // Se a ação atual for 'vincular' ou tiver correspondência
    if (it.acao_sugerida === 'vincular' && (it.match_transacao || (it.match_candidatos && it.match_candidatos.length > 0))) {
        const tx = it.match_transacao || it.match_candidatos[0];
        const candidatos = it.match_candidatos && it.match_candidatos.length > 0 ? it.match_candidatos : [tx];
        
        html += `
        <div class="p-2.5 rounded-xl bg-blue-50/80 dark:bg-blue-950/40 border border-blue-200/90 dark:border-blue-800/70 shadow-2xs space-y-1.5 max-w-[340px]">
            <div class="flex items-center justify-between text-[11px] font-bold text-blue-700 dark:text-blue-300 border-b border-blue-200/60 dark:border-blue-800/50 pb-1">
                <span class="flex items-center gap-1.5">
                    <span class="text-xs">🔗</span> Lançamento no Banco #${tx.id}
                </span>
                <span class="font-black text-xs text-slate-900 dark:text-white">${formatarMoeda(tx.valor)}</span>
            </div>
            
            <div class="text-xs font-bold text-slate-800 dark:text-slate-100 truncate" title="${escapeHtml(tx.descricao)}">
                ${escapeHtml(tx.descricao)}
            </div>
            
            <div class="grid grid-cols-2 gap-x-2 text-[10px] text-slate-500 dark:text-slate-400 font-medium">
                <div>📅 <strong>Data:</strong> ${tx.data}</div>
                <div>🏦 <strong>Conta:</strong> ${escapeHtml(tx.conta)}</div>
            </div>
            
            <div class="text-[10px] text-slate-500 dark:text-slate-400">
                🏷️ <strong>Cat:</strong> <span class="font-semibold text-blue-800 dark:text-blue-300">${escapeHtml(tx.categoria)}</span>
                ${tx.subcategoria && tx.subcategoria !== 'Geral' ? `<span class="text-slate-400"> › ${escapeHtml(tx.subcategoria)}</span>` : ''}
            </div>

            ${candidatos.length > 1 ? `
            <div class="pt-1.5 border-t border-blue-200/50 dark:border-blue-800/40">
                <label class="block text-[9px] font-bold uppercase tracking-wider text-blue-600 dark:text-blue-400 mb-1">
                    Selecionar outro lançamento (${candidatos.length} opções):
                </label>
                <select class="w-full text-[10px] py-1 px-1.5 rounded-lg bg-white dark:bg-slate-900 border border-blue-300 dark:border-blue-700 text-slate-800 dark:text-slate-200 font-semibold focus:outline-none focus:ring-1 focus:ring-blue-500"
                        onchange="selecionarMatchItem(${idx}, this.value)">
                    ${candidatos.map(c => `
                        <option value="${c.id}" ${c.id === (it.transacao_id_sugerida || tx.id) ? 'selected' : ''}>
                            #${c.id} (${c.data}) - ${escapeHtml(c.descricao)} (${formatarMoeda(c.valor)})
                        </option>
                    `).join('')}
                </select>
            </div>
            ` : ''}
        </div>
        `;
    } else {
        html += `
        <div class="space-y-1">
            ${it.match_detalhe ? `<div class="text-blue-600 dark:text-blue-400 font-semibold text-xs">${it.match_detalhe}</div>` : ''}
            ${it.tipo_alerta === 'drive_99' ? '<div class="text-amber-600 dark:text-amber-400 font-bold text-xs">🚗 Receita 99 / Drive (Carlos)</div>' : ''}
            ${it.tipo_alerta === 'transferencia_interna' ? '<div class="text-purple-600 dark:text-purple-400 font-bold text-xs">🔄 Reserva / Transferência entre Contas</div>' : ''}
            ${it.tipo_alerta === 'paga_leve' ? '<div class="text-pink-600 dark:text-pink-400 font-bold text-xs">💳 Parcela Paga Leve</div>' : ''}
            <div class="text-[11px] text-slate-500 dark:text-slate-400 font-medium">
                🏷️ Cat: <span class="font-semibold text-slate-700 dark:text-slate-300">${it.categoria_sugerida}</span>
                ${it.subcategoria_sugerida && it.subcategoria_sugerida !== 'Geral' ? `<span class="text-slate-400"> › ${it.subcategoria_sugerida}</span>` : ''}
            </div>
        </div>
        `;
    }
    return html;
}

function selecionarMatchItem(idx, selectedId) {
    if (dadosPreviaGlobal && dadosPreviaGlobal.itens[idx]) {
        const it = dadosPreviaGlobal.itens[idx];
        const selIdInt = parseInt(selectedId, 10);
        it.transacao_id_sugerida = selIdInt;
        if (it.match_candidatos) {
            const matchEscolhido = it.match_candidatos.find(c => c.id === selIdInt);
            if (matchEscolhido) {
                it.match_transacao = matchEscolhido;
                it.categoria_sugerida = matchEscolhido.categoria;
                it.subcategoria_sugerida = matchEscolhido.subcategoria;
            }
        }
        const tdDetalhe = document.getElementById(`detalhe-match-${idx}`);
        if (tdDetalhe) {
            tdDetalhe.innerHTML = renderizarDetalheMatch(it, idx);
        }
    }
}

function alterarAcaoItem(idx, novaAcao) {
    if (dadosPreviaGlobal && dadosPreviaGlobal.itens[idx]) {
        const it = dadosPreviaGlobal.itens[idx];
        it.acao_sugerida = novaAcao;

        const badgeSpan = document.getElementById(`badge-acao-${idx}`);
        if (badgeSpan) {
            badgeSpan.textContent = novaAcao.toUpperCase();
            badgeSpan.className = `px-2 py-0.5 rounded text-[11px] font-bold ${
                novaAcao === 'vincular' ? 'bg-blue-500/15 text-blue-600 dark:text-blue-400' :
                novaAcao === 'transferencia' ? 'bg-purple-500/15 text-purple-600 dark:text-purple-400' :
                novaAcao === 'ignorar' ? 'bg-slate-500/15 text-slate-600 dark:text-slate-400' :
                'bg-emerald-500/15 text-emerald-600 dark:text-emerald-400'
            }`;
        }

        const tdDetalhe = document.getElementById(`detalhe-match-${idx}`);
        if (tdDetalhe) {
            tdDetalhe.innerHTML = renderizarDetalheMatch(it, idx);
        }

        const tr = document.querySelector(`.item-row[data-idx="${idx}"]`);
        if (tr) tr.dataset.acao = novaAcao;
    }
}"""

assert target_bloco in content, "target_bloco não encontrado"
content = content.replace(target_bloco, novo_bloco, 1)

# Patch confirmarConciliacaoLote to include descricao
target_confirmar = """        // Montar payload de decisões
        const decisoes = dadosPreviaGlobal.itens.map((it, idx) => ({
            item_id: idx + 1,
            acao: it.acao_sugerida,
            transacao_id: it.transacao_id_sugerida,
            categoria: it.categoria_sugerida,
            subcategoria: it.subcategoria_sugerida,
            motivo: it.motivo_ignorado || "Aprovado pelo usuário"
        }));"""

new_confirmar = """        // Montar payload de decisões com suporte a descrição editada
        const decisoes = dadosPreviaGlobal.itens.map((it, idx) => ({
            item_id: idx + 1,
            acao: it.acao_sugerida,
            transacao_id: it.transacao_id_sugerida,
            descricao: it.descricao_editada || it.descricao,
            descricao_original: it.descricao,
            categoria: it.categoria_sugerida,
            subcategoria: it.subcategoria_sugerida,
            motivo: it.motivo_ignorado || "Aprovado pelo usuário"
        }));"""

assert target_confirmar in content, "target_confirmar não encontrado"
content = content.replace(target_confirmar, new_confirmar, 1)

# Add demo_novembro hook at the end of script
target_fim_script = "</script>"
new_fim_script = """window.addEventListener('DOMContentLoaded', () => {
    carregarVisaoAnual();
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.get('demo_novembro') === '1') {
        carregarDemoNovembro();
    }
});

async function carregarDemoNovembro() {
    try {
        const resp = await fetch('/api/conciliacao/demo_novembro');
        if (resp.ok) {
            const data = await resp.json();
            trocarAbaConciliacao('aba-importar');
            exibirPreviaConciliacao(data);
        }
    } catch (e) {
        console.error("Erro ao carregar demo novembro:", e);
    }
}
</script>"""

assert target_fim_script in content, "target_fim_script não encontrado"
content = content.replace(target_fim_script, new_fim_script, 1)

with open('templates/conciliacao.html', 'wb') as f:
    f.write(content.encode('utf-8'))

print("templates/conciliacao.html atualizado com sucesso!")

