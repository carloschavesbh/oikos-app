import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    c = f.read()

# 1. Atualizar o botão de ação nas linhas de transações para o Toggle com Joinha 👍 / 👎
# Nas transações atrasadas:
antigo_btn_atrasadas = """                <!-- Botão Compacto: Registrar Pagamento -->
                <button type="button"
                        onclick="baixarConta({{ t.id }}, '{{ t.descricao | replace("'", "\\'") }}')" 
                        id="btn-acao-{{ t.id }}"
                        title="Registrar pagamento"
                        aria-label="Registrar pagamento de {{ t.descricao }}"
                        class="touch-target w-8 h-8 rounded-lg bg-transparent hover:bg-emerald-500/10 dark:hover:bg-emerald-500/15 text-slate-400 hover:text-emerald-600 dark:text-slate-500 dark:hover:text-emerald-400 border border-transparent hover:border-emerald-500/20 dark:hover:border-emerald-500/30 flex items-center justify-center transition active:scale-95 focus:outline-none focus:ring-2 focus:ring-emerald-500 cursor-pointer">
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2.2" d="m4.5 12.75 6 6 9-13.5"/></svg>
                </button>"""

novo_btn_toggle = """                <!-- Botão de Status Rápido: Joinha 👍 (Pago) vs 👎 (Pendente) -->
                <button type="button"
                        onclick="aoClicarToggleStatus(event, {{ t.id }})"
                        id="btn-status-toggle-{{ t.id }}"
                        title="{% if t.pago == 1 %}Pago / Confirmado (Clique para alternar para Pendente){% else %}Pendente (Clique para confirmar baixa){% endif %}"
                        class="touch-target w-8 h-8 rounded-full flex items-center justify-center transition active:scale-90 cursor-pointer shadow-xs border {% if t.pago == 1 %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border-emerald-500/30 hover:bg-emerald-500/25{% else %}bg-slate-100 dark:bg-slate-800 text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 border-slate-200 dark:border-slate-700{% endif %}">
                  <span class="text-sm select-none" id="icone-status-{{ t.id }}">
                    {% if t.pago == 1 %}👍{% else %}👎{% endif %}
                  </span>
                </button>"""

if antigo_btn_atrasadas in c:
    c = c.replace(antigo_btn_atrasadas, novo_btn_toggle)
    print("Botao toggle atrasadas substituido com sucesso!")

# Nas transações normais e subitens:
# Procurar por botão com id="btn-acao-{{ t.id }}"
import re
padrao_btn = re.compile(r'<!-- Botão Compacto: Registrar Pagamento -->\s*<button type="button"\s*onclick="baixarConta\({{ t\.id }}[^>]+id="btn-acao-{{ t\.id }}"[^>]+>.*?</button>', re.DOTALL)
c = padrao_btn.sub(novo_btn_toggle, c)

# 2. Localizar o bloco do Drawer
p_drawer_start = c.find('<!-- GAVETA LATERAL DESLIZANTE PARA DETALHES E EDI')
if p_drawer_start == -1:
    p_drawer_start = c.find('id="drawer-editar-lancamento"')
    p_drawer_start = c.rfind('<div', 0, p_drawer_start)

p_drawer_end = c.find('<!-- MODAL NOVO / EDITAR LANÇAMENTO -->')

print("Pos drawer start:", p_drawer_start)
print("Pos drawer end:", p_drawer_end)

novo_drawer = """<!-- GAVETA LATERAL DESLIZANTE PARA DETALHES E EDIÇÃO DE LANÇAMENTO (ORGANIZZE) -->
<div id="drawer-editar-lancamento" class="fixed inset-0 z-50 pointer-events-none transition-opacity duration-300 opacity-0" aria-hidden="true">
  <!-- Backdrop Escurecido Clicável com Blur -->
  <div id="drawer-lanc-backdrop" onclick="fecharDrawerEditarLancamento()" class="absolute inset-0 bg-black/60 backdrop-blur-xs transition-opacity duration-300"></div>

  <!-- Painel Lateral Deslizante -->
  <div id="drawer-lanc-panel" class="absolute top-0 right-0 h-full w-full max-w-md sm:max-w-lg bg-white dark:bg-slate-900 border-l border-slate-200 dark:border-slate-800 shadow-2xl flex flex-col justify-between transform translate-x-full transition-transform duration-300 ease-in-out pointer-events-auto">
    
    <!-- Cabeçalho do Drawer: Descrição + Badge Tipo + Botão Fechar -->
    <div class="p-4 sm:p-5 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between shrink-0 bg-slate-50/70 dark:bg-slate-900/70">
      <div class="flex items-center gap-3 min-w-0">
        <div id="drawer-view-icone-cat" class="w-10 h-10 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-600 dark:text-emerald-400 flex items-center justify-center text-lg shrink-0 shadow-xs">
          🏷️
        </div>
        <div class="min-w-0">
          <div class="flex items-center gap-2">
            <h3 class="text-base font-black text-slate-900 dark:text-white truncate" id="drawer-view-descricao">Detalhes do Lançamento</h3>
            <span id="drawer-view-badge-tipo" class="text-[10px] font-black uppercase px-2 py-0.5 rounded-full bg-rose-500/15 text-rose-600 dark:text-rose-400 border border-rose-500/25 shrink-0">
              Despesa
            </span>
          </div>
          <p class="text-xs text-slate-500 dark:text-slate-400 truncate" id="drawer-view-subtitulo">Visão rápida e edição ergonômica</p>
        </div>
      </div>
      <button type="button" onclick="fecharDrawerEditarLancamento()" class="w-8 h-8 rounded-xl flex items-center justify-center text-slate-400 hover:text-slate-600 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800 transition cursor-pointer text-base shrink-0" aria-label="Fechar">
        ✕
      </button>
    </div>

    <!-- CORPO DO DRAWER: 2 MODOS (VISUALIZAÇÃO COMPACTA vs FORMULÁRIO DE EDIÇÃO) -->
    <div class="flex-1 overflow-y-auto p-4 sm:p-5 custom-scroll space-y-4">
      
      <!-- MODO VISUALIZAÇÃO COMPACTA (CARDS ERGONÔMICOS ORGANIZZE) -->
      <div id="drawer-bloco-visualizacao" class="space-y-3">
        
        <!-- Badge de Recorrência Se Houver -->
        <div id="drawer-view-recorrencia-container" class="hidden p-2.5 rounded-xl bg-blue-500/10 border border-blue-500/20 flex items-center justify-between">
          <span class="text-xs font-bold text-blue-700 dark:text-blue-300 flex items-center gap-1.5">
            <span>🔁</span> <span id="drawer-view-recorrencia-txt">Despesa fixa • mensal</span>
          </span>
          <span class="text-[10px] font-black px-2 py-0.5 rounded-full bg-blue-500/20 text-blue-600 dark:text-blue-300 uppercase">Recorrente</span>
        </div>

        <!-- Card 1: Valor em Destaque + Juros/Desconto -->
        <div class="p-4 rounded-2xl bg-slate-50 dark:bg-slate-950/70 border border-slate-200/80 dark:border-slate-800/80 text-center">
          <span class="text-[10px] font-bold uppercase tracking-wider text-slate-400 block mb-1">Valor do Lançamento</span>
          <div class="text-2xl sm:text-3xl font-black text-slate-900 dark:text-white" id="drawer-view-valor">
            R$ 0,00
          </div>
          <div id="drawer-view-ajustes" class="hidden text-xs font-semibold text-rose-500 mt-1">
          </div>
        </div>

        <!-- Grid 2x2 com Cards Compactos -->
        <div class="grid grid-cols-2 gap-2.5">
          <!-- Card Categoria -->
          <div class="p-3 rounded-xl bg-slate-50 dark:bg-slate-950/50 border border-slate-200/70 dark:border-slate-800/70">
            <span class="text-[10px] font-bold uppercase tracking-wider text-slate-400 block">Categoria</span>
            <span class="text-xs sm:text-sm font-bold text-slate-900 dark:text-white mt-0.5 block truncate" id="drawer-view-categoria">Alimentação</span>
            <span class="text-[10px] text-slate-500 truncate block" id="drawer-view-subcategoria">Geral</span>
          </div>

          <!-- Card Conta / Cartão -->
          <div class="p-3 rounded-xl bg-slate-50 dark:bg-slate-950/50 border border-slate-200/70 dark:border-slate-800/70">
            <span class="text-[10px] font-bold uppercase tracking-wider text-slate-400 block">Conta / Cartão</span>
            <span class="text-xs sm:text-sm font-bold text-slate-900 dark:text-white mt-0.5 block truncate" id="drawer-view-conta">Mercado Pago</span>
            <span class="text-[10px] text-slate-500 truncate block" id="drawer-view-fatura-info">Conta Corrente</span>
          </div>

          <!-- Card Data -->
          <div class="p-3 rounded-xl bg-slate-50 dark:bg-slate-950/50 border border-slate-200/70 dark:border-slate-800/70">
            <span class="text-[10px] font-bold uppercase tracking-wider text-slate-400 block" id="drawer-view-label-data">Data</span>
            <span class="text-xs sm:text-sm font-bold text-slate-900 dark:text-white mt-0.5 block font-mono" id="drawer-view-data">01/11/2026</span>
          </div>

          <!-- Card Responsável -->
          <div class="p-3 rounded-xl bg-slate-50 dark:bg-slate-950/50 border border-slate-200/70 dark:border-slate-800/70">
            <span class="text-[10px] font-bold uppercase tracking-wider text-slate-400 block">Responsável</span>
            <span class="inline-block mt-1 px-2 py-0.5 rounded-full text-xs font-bold bg-emerald-500/10 text-emerald-600 dark:text-emerald-400 border border-emerald-500/20" id="drawer-view-responsavel">Carlos</span>
          </div>
        </div>

        <!-- Card Situação / Status com Ação Rápida -->
        <div class="p-3 rounded-xl bg-slate-50 dark:bg-slate-950/50 border border-slate-200/70 dark:border-slate-800/70 flex items-center justify-between">
          <div>
            <span class="text-[10px] font-bold uppercase tracking-wider text-slate-400 block">Situação</span>
            <span class="text-xs font-bold" id="drawer-view-status-badge">Pendente</span>
          </div>
          <button type="button" onclick="aoClicarToggleStatusDrawer()" id="btn-toggle-status-drawer"
                  class="px-3 py-1.5 rounded-xl text-xs font-bold border transition cursor-pointer flex items-center gap-1.5 bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700 shadow-2xs hover:border-emerald-500">
            <span id="icone-btn-drawer-status">👍</span>
            <span id="txt-btn-drawer-status">Marcar como Pago</span>
          </button>
        </div>

        <!-- Card Observações / Motivo se houver -->
        <div id="drawer-view-obs-container" class="hidden p-3 rounded-xl bg-slate-50 dark:bg-slate-950/50 border border-slate-200/70 dark:border-slate-800/70">
          <span class="text-[10px] font-bold uppercase tracking-wider text-slate-400 block mb-0.5">Observação</span>
          <p class="text-xs text-slate-700 dark:text-slate-300" id="drawer-view-obs-texto"></p>
        </div>

      </div>

      <!-- MODO FORMULÁRIO DE EDIÇÃO (EXPANSÍVEL) -->
      <form id="form-drawer-editar-lancamento" onsubmit="salvarEdicaoLancamentoDrawer(event)" class="space-y-3.5 hidden">
        <input type="hidden" id="drawer-lanc-id" name="id">
        <input type="hidden" id="drawer-lanc-grupo-parcelamento" name="grupo_parcelamento">

        <!-- Tipo -->
        <div>
          <label class="block text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Tipo de Lançamento</label>
          <div class="grid grid-cols-2 gap-2">
            <label class="flex items-center justify-center gap-2 p-2 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/60 cursor-pointer hover:border-rose-500/50 has-[:checked]:border-rose-500 has-[:checked]:bg-rose-500/10 transition">
              <input type="radio" name="tipo" id="drawer-tipo-despesa" value="despesa" checked class="accent-rose-500">
              <span class="text-xs font-bold text-rose-500 dark:text-rose-400">📉 Despesa</span>
            </label>
            <label class="flex items-center justify-center gap-2 p-2 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/60 cursor-pointer hover:border-emerald-500/50 has-[:checked]:border-emerald-500 has-[:checked]:bg-emerald-500/10 transition">
              <input type="radio" name="tipo" id="drawer-tipo-receita" value="receita" class="accent-emerald-500">
              <span class="text-xs font-bold text-emerald-600 dark:text-emerald-400">📈 Receita</span>
            </label>
          </div>
        </div>

        <!-- Descrição -->
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Descrição *</label>
          <input type="text" id="drawer-lanc-descricao" name="descricao" required placeholder="Adicione uma descrição"
                 class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3.5 py-2 text-xs sm:text-sm font-semibold text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500">
        </div>

        <!-- Data e Valor -->
        <div class="grid grid-cols-2 gap-2.5">
          <div>
            <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1" id="label-drawer-data">Data *</label>
            <input type="date" id="drawer-lanc-data" name="data" required
                   class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-1.5 text-xs font-semibold text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500">
          </div>
          <div>
            <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Valor (R$) *</label>
            <input type="text" inputmode="numeric" id="drawer-lanc-valor" name="valor" required placeholder="R$ 0,00"
                   oninput="aplicarMascaraMoeda(this); calcularTotalFinalDrawerLancamento()"
                   class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-1.5 text-xs font-black text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500">
          </div>
        </div>

        <!-- Grid 2 colunas: Conta/Cartão + Categoria -->
        <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
          <div>
            <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Conta / Cartão *</label>
            <select id="drawer-lanc-conta" name="conta" onchange="aoMudarContaDrawerLancamento(this.value)"
                    class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs font-semibold text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500">
              <optgroup label="Contas Bancárias">
                {% for cb in contas_bancarias %}
                <option value="{{ cb.nome }}" data-tipo="conta">{{ cb.nome }}</option>
                {% endfor %}
              </optgroup>
              <optgroup label="Cartões de Crédito">
                {% for cc in cartoes_credito %}
                <option value="{{ cc.nome }}" data-tipo="cartao">{{ cc.nome }} (Fecha dia {{ cc.dia_fechamento }})</option>
                {% endfor %}
              </optgroup>
            </select>
          </div>
          <div>
            <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Categoria *</label>
            <select id="drawer-lanc-categoria" name="categoria" onchange="aoMudarCategoriaDrawer(this.value)"
                    class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs font-semibold text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500">
            </select>
          </div>
        </div>

        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Subcategoria</label>
          <select id="drawer-lanc-subcategoria" name="subcategoria"
                  class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs font-semibold text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500">
          </select>
        </div>

        <!-- Seletor de Responsável em pílulas compactas -->
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Responsável *</label>
          <div class="grid grid-cols-4 gap-1.5" id="grid-resp-drawer-lanc">
            <button type="button" onclick="definirResponsavelDrawerLancamento('Carlos')" data-resp="Carlos" class="btn-resp-drawer p-1.5 rounded-xl text-xs font-bold border text-center transition cursor-pointer">Carlos</button>
            <button type="button" onclick="definirResponsavelDrawerLancamento('Fernanda')" data-resp="Fernanda" class="btn-resp-drawer p-1.5 rounded-xl text-xs font-bold border text-center transition cursor-pointer">Fernanda</button>
            <button type="button" onclick="definirResponsavelDrawerLancamento('Pedro')" data-resp="Pedro" class="btn-resp-drawer p-1.5 rounded-xl text-xs font-bold border text-center transition cursor-pointer">Pedro</button>
            <button type="button" onclick="definirResponsavelDrawerLancamento('Família')" data-resp="Família" class="btn-resp-drawer p-1.5 rounded-xl text-xs font-bold border text-center transition cursor-pointer">Família</button>
          </div>
          <input type="hidden" id="drawer-lanc-responsavel" name="responsavel" value="Carlos">
        </div>

        <!-- Barra de Ações Secundárias em Ícones (Accordion) -->
        <div class="pt-2 border-t border-slate-200 dark:border-slate-800">
          <div class="flex items-center justify-around gap-2 p-1.5 rounded-2xl bg-slate-100/70 dark:bg-slate-950/60 border border-slate-200 dark:border-slate-800">
            <button type="button" onclick="toggleSecaoAccordionDrawer('recorrencia')" id="btn-icon-sec-recorrencia" title="Repetir / Parcelar"
                    class="w-9 h-9 rounded-full flex items-center justify-center transition cursor-pointer text-sm bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-300 shadow-2xs hover:border-emerald-500 border border-slate-200 dark:border-slate-700">
              🔄
            </button>
            <button type="button" onclick="toggleSecaoAccordionDrawer('observacao')" id="btn-icon-sec-obs" title="Adicionar Observação"
                    class="w-9 h-9 rounded-full flex items-center justify-center transition cursor-pointer text-sm bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-300 shadow-2xs hover:border-emerald-500 border border-slate-200 dark:border-slate-700">
              💬
            </button>
            <button type="button" onclick="toggleSecaoAccordionDrawer('juros')" id="btn-icon-sec-juros" title="Juros / Desconto"
                    class="w-9 h-9 rounded-full flex items-center justify-center transition cursor-pointer text-sm bg-white dark:bg-slate-800 text-slate-700 dark:text-slate-300 shadow-2xs hover:border-emerald-500 border border-slate-200 dark:border-slate-700">
              %
            </button>
          </div>

          <!-- Seções expansíveis do Accordion -->
          <div id="sec-accordion-recorrencia" class="hidden p-3 mt-2 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-2">
            <label class="flex items-center gap-2 cursor-pointer text-xs font-bold text-slate-800 dark:text-slate-200">
              <input type="checkbox" id="drawer-lanc-recorrente" name="recorrente" value="1" onchange="aoAlternarRecorrenciaDrawer()" class="accent-blue-600 rounded">
              <span>🔁 Lançamento Fixo / Recorrente</span>
            </label>
            <div id="bloco-opcoes-recorrencia-drawer" class="hidden space-y-2 pt-1 border-t border-slate-200/60 dark:border-slate-800/60">
              <div class="grid grid-cols-2 gap-2">
                <div>
                  <label class="block text-[10px] font-bold text-slate-400 uppercase">Frequência</label>
                  <select id="drawer-lanc-frequencia" name="frequencia" class="w-full bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg p-1.5 text-xs font-bold text-slate-800 dark:text-white">
                    <option value="mensal" selected>Mensal</option>
                    <option value="quinzenal">Quinzenal</option>
                    <option value="semanal">Semanal</option>
                  </select>
                </div>
                <div>
                  <label class="block text-[10px] font-bold text-slate-400 uppercase">Tipo</label>
                  <select id="drawer-lanc-tipo-termino" name="tipo_termino" onchange="aoMudarTipoTerminoDrawer()" class="w-full bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg p-1.5 text-xs font-bold text-slate-800 dark:text-white">
                    <option value="fixo" selected>Indeterminado / Fixo</option>
                    <option value="parcelado">Parcelado em X vezes</option>
                  </select>
                </div>
              </div>
              <div id="bloco-qtd-parcelas-drawer" class="hidden">
                <label class="block text-[10px] font-bold text-slate-400 uppercase">Número de Parcelas</label>
                <input type="number" id="drawer-lanc-total-parcelas" name="total_parcelas" min="2" max="24" value="4" class="w-24 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg p-1.5 text-xs font-bold text-slate-800 dark:text-white">
              </div>
            </div>
          </div>

          <div id="sec-accordion-observacao" class="hidden p-3 mt-2 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800">
            <label class="block text-[10px] font-bold text-slate-400 uppercase mb-1">Observações / Motivo</label>
            <textarea id="drawer-lanc-motivo-ajuste" name="motivo_ajuste" rows="2" placeholder="Adicione notas ou tags..." class="w-full bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-xl p-2 text-xs font-semibold text-slate-800 dark:text-white"></textarea>
          </div>

          <div id="sec-accordion-juros" class="hidden p-3 mt-2 rounded-xl bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 space-y-2">
            <div class="grid grid-cols-2 gap-2">
              <div>
                <label class="block text-[10px] font-bold text-rose-500 uppercase">+ Juros (R$)</label>
                <input type="text" id="drawer-lanc-juros" name="juros" placeholder="R$ 0,00" oninput="aplicarMascaraMoeda(this); calcularTotalFinalDrawerLancamento()" class="w-full bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg p-1.5 text-xs font-semibold text-slate-800 dark:text-white">
              </div>
              <div>
                <label class="block text-[10px] font-bold text-emerald-600 uppercase">- Desconto (R$)</label>
                <input type="text" id="drawer-lanc-desconto" name="desconto" placeholder="R$ 0,00" oninput="aplicarMascaraMoeda(this); calcularTotalFinalDrawerLancamento()" class="w-full bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg p-1.5 text-xs font-semibold text-slate-800 dark:text-white">
              </div>
            </div>
          </div>
        </div>

        <input type="hidden" id="drawer-lanc-pago" name="pago" value="0">
      </form>

    </div>

    <!-- RODAPÉ ERGONÔMICO COM BOTÕES CIRCULARES (ORGANIZZE) -->
    <div class="p-4 sm:p-5 border-t border-slate-200 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-900/70 flex items-center justify-between shrink-0">
      
      <!-- Esquerda: Botão circular discreto de Lixeira (Excluir) -->
      <button type="button" onclick="excluirLancamentoDoDrawer()" title="Excluir Lançamento"
              class="w-11 h-11 rounded-full flex items-center justify-center text-rose-500 hover:text-white hover:bg-rose-600 bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-900/60 transition active:scale-95 cursor-pointer shadow-xs">
        <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="m14.74 9-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 0 1-2.244 2.077H8.084a2.25 2.25 0 0 1-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 0 0-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 0 1 3.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 0 0-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 0 0-7.5 0"/></svg>
      </button>

      <!-- Centro: Botão circular verde destacado (h-12 w-12) com Check (✓) -->
      <button type="button" onclick="salvarOuConfirmarDrawer()" id="btn-check-drawer" title="Salvar / Confirmar"
              class="w-12 h-12 rounded-full bg-emerald-600 hover:bg-emerald-500 text-white font-black text-xl flex items-center justify-center shadow-lg shadow-emerald-600/30 transition active:scale-90 cursor-pointer">
        ✓
      </button>

      <!-- Direita: Botão circular de Editar / Alternar Modo ou Fechar -->
      <button type="button" onclick="alternarModoEdicaoDrawer()" id="btn-toggle-modo-drawer" title="Editar Lançamento"
              class="w-11 h-11 rounded-full flex items-center justify-center text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-800 bg-slate-100 dark:bg-slate-800/80 border border-slate-200 dark:border-slate-700 transition active:scale-95 cursor-pointer shadow-xs text-base">
        ✏️
      </button>

    </div>
  </div>
</div>\n\n"""

if p_drawer_start != -1 and p_drawer_end != -1:
    c = c[:p_drawer_start] + novo_drawer + c[p_drawer_end:]
    print("Drawer remodelado inserido com sucesso!")

with open('templates/lancamentos.html', 'w', encoding='utf-8') as f:
    f.write(c)

print("Passo 1/2 concluido com sucesso!")

