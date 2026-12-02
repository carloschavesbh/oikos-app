# -*- coding: utf-8 -*-
"""
Atualiza templates/index.html com:
1. Controles compactos nas listas de contas (Registrar pagamento + Menu ⋯)
2. Aviso temporário com [Desfazer] após baixa
3. Reversão segura restabelecendo a conta na tela e recompondo saldos
"""

def main():
    with open('templates/index.html', 'r', encoding='utf-8') as f:
        code = f.read()

    # 1. Substituir botões de Vence Hoje
    alvo_vence_hoje = '''              <div class="flex items-center gap-2 flex-shrink-0">
                <span class="font-bold text-sm sm:text-base text-amber-600 dark:text-amber-400">{{ item.valor | moeda }}</span>
                <button type="button" onclick="confirmarBaixa({{ item.id }}, '{{ item.descricao | replace("'", "\\\\'") }}', '{{ item.valor | moeda }}', '{{ item.conta | replace("'", "\\\\'") }}', {{ item.conta_id or 'null' }}, {{ 'true' if item.conta_definida else 'false' }})" class="touch-target h-10 px-3 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white font-bold text-xs sm:text-sm flex items-center justify-center gap-1.5 shadow-sm transition cursor-pointer">
                  <span>👍</span> <span>Baixar</span>
                </button>
                <button type="button" onclick="abrirModalExcluirConta({{ item.id }}, '{{ item.descricao | replace("'", "\\\\'") }}', '{{ item.valor | moeda }}', '{{ item.data }}')" title="Excluir ou cancelar recorrência" class="touch-target h-10 w-10 rounded-xl bg-slate-100 dark:bg-slate-800/80 hover:bg-rose-50 dark:hover:bg-rose-500/20 active:scale-95 text-slate-400 hover:text-rose-500 dark:hover:text-rose-400 border border-slate-200 dark:border-slate-700/60 hover:border-rose-300 dark:hover:border-rose-500/40 flex items-center justify-center transition cursor-pointer">
                  <span class="text-sm">🗑️</span>
                </button>
              </div>'''

    novo_vence_hoje = '''              <div class="flex items-center gap-1.5 flex-shrink-0">
                <span class="font-bold text-xs sm:text-sm text-amber-600 dark:text-amber-400 mr-1">{{ item.valor | moeda }}</span>
                
                <!-- Botão Compacto: Registrar Pagamento -->
                <button type="button" 
                        onclick="confirmarBaixa({{ item.id }}, '{{ item.descricao | replace("'", "\\\\'") }}', '{{ item.valor | moeda }}', '{{ item.conta | replace("'", "\\\\'") }}', {{ item.conta_id or 'null' }}, {{ 'true' if item.conta_definida else 'false' }})" 
                        title="Registrar pagamento"
                        aria-label="Registrar pagamento de {{ item.descricao }} ({{ item.valor | moeda }})"
                        class="touch-target w-9 h-9 sm:w-8 sm:h-8 rounded-xl bg-emerald-500/15 hover:bg-emerald-500 text-emerald-600 dark:text-emerald-400 hover:text-white border border-emerald-500/30 flex items-center justify-center transition active:scale-95 shadow-xs focus:outline-none focus:ring-2 focus:ring-emerald-500 cursor-pointer">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
                </button>

                <!-- Menu de Ações Secundárias ⋯ -->
                <div class="relative dropdown-acoes-menu">
                  <button type="button" 
                          onclick="toggleMenuAcoes(event, 'menu-vh-{{ item.id }}')"
                          title="Mais opções"
                          aria-label="Mais opções para {{ item.descricao }}"
                          aria-haspopup="true"
                          class="touch-target w-9 h-9 sm:w-8 sm:h-8 rounded-xl bg-slate-100 dark:bg-slate-800/80 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border border-slate-200 dark:border-slate-700/60 flex items-center justify-center transition active:scale-95 focus:outline-none focus:ring-2 focus:ring-slate-400 cursor-pointer">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M6.75 12a.75.75 0 1 1-1.5 0 .75.75 0 0 1 1.5 0ZM12.75 12a.75.75 0 1 1-1.5 0 .75.75 0 0 1 1.5 0ZM18.75 12a.75.75 0 1 1-1.5 0 .75.75 0 0 1 1.5 0Z"/></svg>
                  </button>

                  <div id="menu-vh-{{ item.id }}" 
                       class="menu-dropdown-conteudo hidden absolute right-0 top-full mt-1.5 w-52 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1 z-50 text-xs font-semibold text-slate-700 dark:text-slate-200">
                    <a href="/lancamentos?busca={{ item.descricao | urlencode }}" 
                       class="flex items-center gap-2 px-3.5 py-2.5 hover:bg-slate-50 dark:hover:bg-slate-800 transition">
                      <svg class="w-3.5 h-3.5 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="m16.862 4.487 1.687-1.688a1.875 1.875 0 1 1 2.652 2.652L10.582 16.07a4.5 4.5 0 0 1-1.897 1.13L6 18l.8-2.685a4.5 4.5 0 0 1 1.13-1.897l8.932-8.931Zm0 0L19.5 7.125M18 14v4.75A2.25 2.25 0 0 1 15.75 21H5.25A2.25 2.25 0 0 1 3 18.75V8.25A2.25 2.25 0 0 1 5.25 6H10"/></svg>
                      <span>Ver / Editar em Lançamentos</span>
                    </a>
                    <button type="button" 
                            onclick="fecharTodosMenusAcoes(); abrirModalExcluirConta({{ item.id }}, '{{ item.descricao | replace("'", "\\\\'") }}', '{{ item.valor | moeda }}', '{{ item.data }}')"
                            class="w-full flex items-center gap-2 px-3.5 py-2.5 text-rose-500 hover:bg-rose-50 dark:hover:bg-rose-950/40 transition text-left border-t border-slate-100 dark:border-slate-800/80">
                      <svg class="w-3.5 h-3.5 text-rose-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="m14.74 9-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 0 1-2.244 2.077H8.084a2.25 2.25 0 0 1-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 0 0-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 0 1 3.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 0 0-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 0 0-7.5 0"/></svg>
                      <span>Excluir ou Cancelar</span>
                    </button>
                  </div>
                </div>
              </div>'''

    assert alvo_vence_hoje in code, "alvo_vence_hoje não encontrado em index.html"
    code = code.replace(alvo_vence_hoje, novo_vence_hoje, 1)

    # 2. Substituir botões de Atrasadas
    alvo_atrasadas = '''              <div class="flex items-center gap-2 flex-shrink-0">
                <span class="font-bold text-xs sm:text-sm text-rose-500 dark:text-rose-400">{{ item.valor | moeda }}</span>
                <button type="button" onclick="confirmarBaixa({{ item.id }}, '{{ item.descricao | replace("'", "\\\\'") }}', '{{ item.valor | moeda }}', '{{ item.conta | replace("'", "\\\\'") }}', {{ item.conta_id or 'null' }}, {{ 'true' if item.conta_definida else 'false' }})" class="touch-target h-10 px-3 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white font-bold text-xs sm:text-sm flex items-center justify-center gap-1.5 shadow-sm transition cursor-pointer">
                  <span>👍</span> <span>Pagar</span>
                </button>
                <button type="button" onclick="abrirModalExcluirConta({{ item.id }}, '{{ item.descricao | replace("'", "\\\\'") }}', '{{ item.valor | moeda }}', '{{ item.data }}')" title="Excluir ou cancelar recorrência" class="touch-target h-10 w-10 rounded-xl bg-slate-100 dark:bg-slate-800/80 hover:bg-rose-50 dark:hover:bg-rose-500/20 active:scale-95 text-slate-400 hover:text-rose-500 dark:hover:text-rose-400 border border-slate-200 dark:border-slate-700/60 hover:border-rose-300 dark:hover:border-rose-500/40 flex items-center justify-center transition cursor-pointer">
                  <span class="text-sm">🗑️</span>
                </button>
              </div>'''

    novo_atrasadas = '''              <div class="flex items-center gap-1.5 flex-shrink-0">
                <span class="font-bold text-xs sm:text-sm text-rose-500 dark:text-rose-400 mr-1">{{ item.valor | moeda }}</span>
                
                <!-- Botão Compacto: Registrar Pagamento -->
                <button type="button" 
                        onclick="confirmarBaixa({{ item.id }}, '{{ item.descricao | replace("'", "\\\\'") }}', '{{ item.valor | moeda }}', '{{ item.conta | replace("'", "\\\\'") }}', {{ item.conta_id or 'null' }}, {{ 'true' if item.conta_definida else 'false' }})" 
                        title="Registrar pagamento"
                        aria-label="Registrar pagamento de {{ item.descricao }} ({{ item.valor | moeda }})"
                        class="touch-target w-9 h-9 sm:w-8 sm:h-8 rounded-xl bg-emerald-500/15 hover:bg-emerald-500 text-emerald-600 dark:text-emerald-400 hover:text-white border border-emerald-500/30 flex items-center justify-center transition active:scale-95 shadow-xs focus:outline-none focus:ring-2 focus:ring-emerald-500 cursor-pointer">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="m4.5 12.75 6 6 9-13.5"/></svg>
                </button>

                <!-- Menu de Ações Secundárias ⋯ -->
                <div class="relative dropdown-acoes-menu">
                  <button type="button" 
                          onclick="toggleMenuAcoes(event, 'menu-atrasada-{{ item.id }}')"
                          title="Mais opções"
                          aria-label="Mais opções para {{ item.descricao }}"
                          aria-haspopup="true"
                          class="touch-target w-9 h-9 sm:w-8 sm:h-8 rounded-xl bg-slate-100 dark:bg-slate-800/80 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white border border-slate-200 dark:border-slate-700/60 flex items-center justify-center transition active:scale-95 focus:outline-none focus:ring-2 focus:ring-slate-400 cursor-pointer">
                    <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.5" d="M6.75 12a.75.75 0 1 1-1.5 0 .75.75 0 0 1 1.5 0ZM12.75 12a.75.75 0 1 1-1.5 0 .75.75 0 0 1 1.5 0ZM18.75 12a.75.75 0 1 1-1.5 0 .75.75 0 0 1 1.5 0Z"/></svg>
                  </button>

                  <div id="menu-atrasada-{{ item.id }}" 
                       class="menu-dropdown-conteudo hidden absolute right-0 top-full mt-1.5 w-52 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 shadow-xl py-1 z-50 text-xs font-semibold text-slate-700 dark:text-slate-200">
                    <a href="/lancamentos?busca={{ item.descricao | urlencode }}" 
                       class="flex items-center gap-2 px-3.5 py-2.5 hover:bg-slate-50 dark:hover:bg-slate-800 transition">
                      <svg class="w-3.5 h-3.5 text-slate-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="m16.862 4.487 1.687-1.688a1.875 1.875 0 1 1 2.652 2.652L10.582 16.07a4.5 4.5 0 0 1-1.897 1.13L6 18l.8-2.685a4.5 4.5 0 0 1 1.13-1.897l8.932-8.931Zm0 0L19.5 7.125M18 14v4.75A2.25 2.25 0 0 1 15.75 21H5.25A2.25 2.25 0 0 1 3 18.75V8.25A2.25 2.25 0 0 1 5.25 6H10"/></svg>
                      <span>Ver / Editar em Lançamentos</span>
                    </a>
                    <button type="button" 
                            onclick="fecharTodosMenusAcoes(); abrirModalExcluirConta({{ item.id }}, '{{ item.descricao | replace("'", "\\\\'") }}', '{{ item.valor | moeda }}', '{{ item.data }}')"
                            class="w-full flex items-center gap-2 px-3.5 py-2.5 text-rose-500 hover:bg-rose-50 dark:hover:bg-rose-950/40 transition text-left border-t border-slate-100 dark:border-slate-800/80">
                      <svg class="w-3.5 h-3.5 text-rose-400" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="m14.74 9-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 0 1-2.244 2.077H8.084a2.25 2.25 0 0 1-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 0 0-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 0 1 3.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 0 0-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 0 0-7.5 0"/></svg>
                      <span>Excluir ou Cancelar</span>
                    </button>
                  </div>
                </div>
              </div>'''

    assert alvo_atrasadas in code, "alvo_atrasadas não encontrado em index.html"
    code = code.replace(alvo_atrasadas, novo_atrasadas, 1)

    # 3. Atualizar o listener do modal de baixa e adicionar reversão com toast
    alvo_script_baixa = '''      if (data.sucesso) {
        showToast('Baixa Concluída', data.mensagem);
        atualizarDashboardAposAcao(data.novos_totais, id);
      } else {
        showToast('Erro ao Baixar', data.erro || 'Falha ao processar pagamento.', true);
      }'''

    novo_script_baixa = '''      if (data.sucesso) {
        // Exibir Toast com ação [Desfazer]
        const descConta = (document.getElementById(`conta-row-${id}`)?.querySelector('p.truncate')?.textContent) || 'Conta';
        showToast(
          'Baixa Concluída', 
          data.mensagem, 
          false, 
          '↩️ Desfazer', 
          () => executarReversaoPagamentoIndex(id, descConta)
        );
        atualizarDashboardAposAcao(data.novos_totais, id);
      } else {
        showToast('Erro ao Baixar', data.erro || 'Falha ao processar pagamento.', true);
      }'''

    assert alvo_script_baixa in code, "alvo_script_baixa não encontrado em index.html"
    code = code.replace(alvo_script_baixa, novo_script_baixa, 1)

    # 4. Adicionar a função executarReversaoPagamentoIndex no script de index.html
    alvo_funcao_reversao = '''  async function executarExclusaoConta(escopo) {'''

    nova_funcao_reversao = '''  async function executarReversaoPagamentoIndex(transacaoId, descConta) {
    if (!confirm(`Deseja desfazer o pagamento de "${descConta}" e retornar a conta para pendente?`)) {
      return;
    }
    try {
      const resp = await fetch(`/api/pagamento/desfazer/${transacaoId}`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ motivo: 'Reversão solicitada pelo usuário na Visão Geral' })
      });
      const data = await resp.json();
      if (data.sucesso) {
        showToast('Pagamento Desfeito', data.mensagem);
        // Reexibir a linha da conta no dashboard
        const linha = document.getElementById(`conta-row-${transacaoId}`);
        if (linha) {
          linha.classList.remove('hidden');
        }
        // Atualizar totais do dashboard
        if (data.novos_totais) {
          atualizarDashboardAposAcao(data.novos_totais, null);
        }
      } else {
        showToast('Erro ao Desfazer', data.erro || 'Falha ao reverter pagamento.', true);
      }
    } catch (err) {
      showToast('Erro de Conexão', err.message, true);
    }
  }

  async function executarExclusaoConta(escopo) {'''

    assert alvo_funcao_reversao in code, "alvo_funcao_reversao não encontrado"
    code = code.replace(alvo_funcao_reversao, nova_funcao_reversao, 1)

    with open('templates/index.html', 'w', encoding='utf-8') as f:
        f.write(code)

    print("templates/index.html atualizado com sucesso!")

if __name__ == '__main__':
    main()

