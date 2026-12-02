import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Atualizar botão Editar Lançamento no menu ⋯ para chamar abrirGavetaEditarLancamentoDireto
content = content.replace("abrirModalEditarLancamentoDireto(", "abrirGavetaEditarLancamentoDireto(")

# 2. Adicionar HTML da Gaveta Lateral (DRAWER) antes de <!-- MODAL NOVO / EDITAR LANÇAMENTO -->
html_drawer = """<!-- GAVETA LATERAL DESLIZANTE PARA DETALHES E EDIÇÃO DE LANÇAMENTO (DRAWER) -->
<div id="drawer-editar-lancamento" class="fixed inset-0 z-50 pointer-events-none transition-opacity duration-300 opacity-0" aria-hidden="true">
  <!-- Backdrop Escurecido Clicável -->
  <div id="drawer-lanc-backdrop" onclick="fecharDrawerEditarLancamento()" class="absolute inset-0 bg-black/60 backdrop-blur-xs transition-opacity duration-300"></div>

  <!-- Painel Lateral Deslizante -->
  <div id="drawer-lanc-panel" class="absolute top-0 right-0 h-full w-full max-w-lg bg-white dark:bg-slate-900 border-l border-slate-200 dark:border-slate-800 shadow-2xl flex flex-col justify-between transform translate-x-full transition-transform duration-300 ease-in-out pointer-events-auto">
    <!-- Cabeçalho do Drawer -->
    <div class="p-4 sm:p-5 border-b border-slate-200 dark:border-slate-800 flex items-center justify-between shrink-0 bg-slate-50/60 dark:bg-slate-900/60">
      <div class="flex items-center gap-2.5">
        <div class="w-9 h-9 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-600 dark:text-emerald-400 flex items-center justify-center text-lg shadow-xs">
          ✏️
        </div>
        <div>
          <h3 class="text-base font-black text-slate-900 dark:text-white" id="drawer-lanc-titulo">Detalhes & Edição do Lançamento</h3>
          <p class="text-xs text-slate-500 dark:text-slate-400" id="drawer-lanc-subtitulo">Edite valores, forma de pagamento, responsável e recorrência.</p>
        </div>
      </div>
      <button type="button" onclick="fecharDrawerEditarLancamento()" class="w-8 h-8 rounded-lg flex items-center justify-center text-slate-400 hover:text-slate-600 dark:hover:text-white hover:bg-slate-100 dark:hover:bg-slate-800 transition cursor-pointer text-lg" aria-label="Fechar Gaveta">
        ✕
      </button>
    </div>

    <!-- Formulário no Corpo do Drawer com Scroll Confortável -->
    <form id="form-drawer-editar-lancamento" onsubmit="salvarEdicaoLancamentoDrawer(event)" class="p-4 sm:p-5 space-y-4 overflow-y-auto flex-1 custom-scroll">
      <input type="hidden" id="drawer-lanc-id" name="id">
      <input type="hidden" id="drawer-lanc-grupo-parcelamento" name="grupo_parcelamento">

      <!-- Seletor Tipo: Despesa vs Receita -->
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
        <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Descrição do Lançamento *</label>
        <input type="text" id="drawer-lanc-descricao" name="descricao" required placeholder="Ex: WellHub Júnior, Mercado..."
               class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3.5 py-2.5 text-xs sm:text-sm font-semibold text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500">
      </div>

      <!-- Data e Valor (2 colunas) -->
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1" id="label-drawer-data">Data de Vencimento / Realização *</label>
          <input type="date" id="drawer-lanc-data" name="data" required
                 class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs sm:text-sm font-semibold text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500">
        </div>
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Valor (R$) *</label>
          <input type="text" inputmode="numeric" id="drawer-lanc-valor" name="valor" required placeholder="R$ 0,00"
                 oninput="aplicarMascaraMoeda(this); calcularTotalFinalDrawerLancamento()"
                 class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs sm:text-sm font-black text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500">
        </div>
      </div>

      <!-- Ajustes Opcionais: Juros, Desconto e Motivo -->
      <details id="drawer-detalhes-juros-descontos" class="group rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50 dark:bg-slate-950/70 p-2.5 sm:p-3 transition">
        <summary class="flex items-center justify-between cursor-pointer select-none list-none text-xs font-bold text-slate-700 dark:text-slate-300">
          <span class="flex items-center gap-1.5">
            <span class="text-slate-400 group-open:rotate-90 transition-transform text-[10px]">▶</span>
            <span>Acréscimos / Deduções (Opcional)</span>
          </span>
          <span id="drawer-badge-valor-final" class="text-xs font-black text-slate-800 dark:text-white">Total: R$ 0,00</span>
        </summary>
        
        <div class="pt-2.5 mt-2 border-t border-slate-200/60 dark:border-slate-800/60 space-y-2">
          <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
            <div>
              <label class="block text-[10px] font-bold text-rose-500 dark:text-rose-400 uppercase tracking-wider mb-1">+ Juros / Encargos (R$)</label>
              <input type="text" inputmode="numeric" id="drawer-lanc-juros" name="juros" placeholder="R$ 0,00" oninput="aplicarMascaraMoeda(this); calcularTotalFinalDrawerLancamento()"
                     class="w-full px-3 py-1.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg text-xs text-slate-900 dark:text-white font-semibold focus:outline-none focus:border-rose-500">
            </div>
            <div>
              <label class="block text-[10px] font-bold text-emerald-600 dark:text-emerald-400 uppercase tracking-wider mb-1">- Desconto / Abatimento (R$)</label>
              <input type="text" inputmode="numeric" id="drawer-lanc-desconto" name="desconto" placeholder="R$ 0,00" oninput="aplicarMascaraMoeda(this); calcularTotalFinalDrawerLancamento()"
                     class="w-full px-3 py-1.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg text-xs text-slate-900 dark:text-white font-semibold focus:outline-none focus:border-emerald-500">
            </div>
          </div>
          <div>
            <label class="block text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Motivo do Ajuste</label>
            <input type="text" id="drawer-lanc-motivo-ajuste" name="motivo_ajuste" placeholder="Ex: Desconto pontualidade, Taxa de parcelamento..."
                   class="w-full px-3 py-1.5 bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 rounded-lg text-xs text-slate-900 dark:text-white focus:outline-none focus:border-emerald-500">
          </div>
        </div>
      </details>

      <!-- Categorias e Subcategorias Hierárquicas Cerbasi -->
      <div class="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Categoria *</label>
          <select id="drawer-lanc-categoria" name="categoria" required onchange="aoMudarCategoriaDrawer(this.value)"
                  class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs sm:text-sm font-semibold text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500">
            <!-- Populado dinamicamente com hierarquia oficial Cerbasi -->
          </select>
        </div>
        <div>
          <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Subcategoria</label>
          <select id="drawer-lanc-subcategoria" name="subcategoria"
                  class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3 py-2 text-xs sm:text-sm font-semibold text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500">
            <!-- Populado dinamicamente de acordo com a categoria selecionada -->
          </select>
        </div>
      </div>

      <!-- Responsável pelo Gasto -->
      <div>
        <label class="block text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1">Responsável pelo Gasto *</label>
        <input type="hidden" name="responsavel" id="drawer-lanc-responsavel" value="Carlos">
        <div class="grid grid-cols-2 sm:grid-cols-5 gap-1.5 sm:gap-2" id="grid-drawer-responsavel">
          <button type="button" onclick="definirResponsavelDrawerLancamento('Carlos')" data-resp="Carlos"
                  class="btn-resp-drawer flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-slate-50 dark:bg-slate-950/60 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-800">
            Carlos
          </button>
          <button type="button" onclick="definirResponsavelDrawerLancamento('Fernanda')" data-resp="Fernanda"
                  class="btn-resp-drawer flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-slate-50 dark:bg-slate-950/60 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-800">
            Fernanda
          </button>
          <button type="button" onclick="definirResponsavelDrawerLancamento('Pedro')" data-resp="Pedro"
                  class="btn-resp-drawer flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-slate-50 dark:bg-slate-950/60 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-800">
            Pedro
          </button>
          <button type="button" onclick="definirResponsavelDrawerLancamento('Família')" data-resp="Família"
                  class="btn-resp-drawer flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-slate-50 dark:bg-slate-950/60 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-800">
            Família
          </button>
          <button type="button" onclick="definirResponsavelDrawerLancamento('Outro')" data-resp="Outro"
                  class="btn-resp-drawer flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-slate-50 dark:bg-slate-950/60 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-800">
            Outro
          </button>
        </div>
      </div>

      <!-- Forma de Pagamento / Origem (Contas Bancárias vs Cartões de Crédito) -->
      <div>
        <label class="block text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Forma de Pagamento / Origem *</label>
        <select id="drawer-lanc-conta" name="conta" required onchange="aoMudarContaDrawerLancamento(this.value)"
                class="w-full bg-slate-50 dark:bg-slate-950 border border-slate-200 dark:border-slate-800 rounded-xl px-3.5 py-2.5 text-xs sm:text-sm font-bold text-slate-900 dark:text-white focus:outline-none focus:ring-2 focus:ring-emerald-500">
          <optgroup label="🏦 Contas Bancárias / Caixa">
            {% for c in contas_bancarias %}
            <option value="{{ c.nome }}" data-tipo="conta" data-id="{{ c.id }}">{{ c.nome }}</option>
            {% else %}
            <option value="Mercado Pago" data-tipo="conta" data-id="1">Mercado Pago</option>
            <option value="Dinheiro / Carteira" data-tipo="conta" data-id="2">Dinheiro / Carteira</option>
            <option value="99Pay" data-tipo="conta" data-id="1779">99Pay</option>
            {% endfor %}
          </optgroup>
          <optgroup label="💳 Cartões de Crédito">
            {% for crd in cartoes_credito %}
            <option value="{{ crd.nome }}" data-tipo="cartao" data-id="{{ crd.id }}">{{ crd.nome }} (Fecha dia {{ crd.dia_fechamento }})</option>
            {% else %}
            <option value="Cartão Inter Aparecida" data-tipo="cartao" data-id="40">Cartão Inter Aparecida (Fecha dia 1)</option>
            {% endfor %}
          </optgroup>
        </select>

        <!-- Badge explicativa dinâmica da forma de pagamento -->
        <div id="drawer-aviso-migracao-cartao" class="hidden mt-2 p-2.5 rounded-xl bg-orange-500/10 border border-orange-500/25 text-xs text-orange-700 dark:text-orange-300 space-y-1">
          <div class="font-bold flex items-center gap-1.5">
            <span>💳</span> Faturamento no Cartão de Crédito
          </div>
          <p class="text-[11px] text-slate-600 dark:text-slate-300">
            A despesa será faturada na fatura aberta do cartão (vencimento do ciclo correspondente), <strong>desvinculando a saída imediata da conta corrente</strong> e sem duplicar o saldo bancário.
          </p>
        </div>

        <div id="drawer-aviso-conta-bancaria" class="mt-2 p-2 rounded-xl bg-slate-100 dark:bg-slate-800/50 border border-slate-200 dark:border-slate-700/60 text-[11px] text-slate-600 dark:text-slate-300 flex items-center gap-1.5">
          <span>🏦</span> <span>Débito direto no saldo da conta selecionada.</span>
        </div>
      </div>

      <!-- Situação de Pagamento -->
      <div id="bloco-drawer-situacao-pagamento" class="p-3 bg-slate-50 dark:bg-slate-950/60 border border-slate-200 dark:border-slate-800 rounded-xl">
        <label class="flex items-center gap-2.5 cursor-pointer select-none">
          <input type="checkbox" id="drawer-lanc-pago" name="pago" value="1" class="w-4 h-4 accent-emerald-500 rounded">
          <div class="min-w-0">
            <span class="text-xs text-slate-800 dark:text-slate-200 font-bold block">
              Já liquidado / efetivamente pago
            </span>
            <span class="text-[10px] text-slate-500 dark:text-slate-400 block">
              Se desmarcado, permanece como pendência até o vencimento
            </span>
          </div>
        </label>
      </div>

      <!-- Seção "Recorrência / Repetição" -->
      <div class="p-3.5 bg-slate-50 dark:bg-slate-950/70 border border-slate-200 dark:border-slate-800 rounded-xl space-y-3">
        <label class="flex items-center gap-2.5 cursor-pointer select-none">
          <input type="checkbox" id="drawer-lanc-recorrente" name="recorrente" value="1" onchange="aoAlternarRecorrenciaDrawer()" class="w-4 h-4 rounded text-blue-600 focus:ring-blue-500 border-slate-300 dark:border-slate-700 accent-blue-600">
          <div class="min-w-0">
            <span class="text-xs font-bold text-slate-800 dark:text-slate-200 flex items-center gap-1.5">
              <span>🔁</span> Despesa Fixa / Recorrente
            </span>
            <span class="text-[10px] text-slate-500 dark:text-slate-400 block">
              Definir periodicidade (Mensal, Quinzenal ou Semanal) e parcelamento
            </span>
          </div>
        </label>

        <div id="bloco-opcoes-recorrencia-drawer" class="hidden space-y-3 pt-2.5 border-t border-slate-200/80 dark:border-slate-800/80">
          <!-- Frequência -->
          <div>
            <label class="block text-[10px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Frequência da Repetição</label>
            <select id="drawer-lanc-frequencia" name="frequencia" class="w-full bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-800 rounded-xl px-3 py-2 text-xs font-semibold text-slate-900 dark:text-white focus:ring-2 focus:ring-blue-500">
              <option value="mensal" selected>Mensal (padrão)</option>
              <option value="quinzenal">Quinzenal</option>
              <option value="semanal">Semanal</option>
            </select>
          </div>

          <!-- Término: Indeterminado vs Parcelado -->
          <div>
            <label class="block text-[10px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Duração / Término</label>
            <div class="grid grid-cols-2 gap-2">
              <label class="flex items-center gap-2 p-2 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 cursor-pointer text-xs font-semibold text-slate-800 dark:text-slate-200">
                <input type="radio" name="tipo_termino" id="drawer-termino-fixo" value="fixo" checked onchange="aoMudarTipoTerminoDrawer()" class="accent-blue-600">
                <span>Indeterminado / Fixo</span>
              </label>
              <label class="flex items-center gap-2 p-2 rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 cursor-pointer text-xs font-semibold text-slate-800 dark:text-slate-200">
                <input type="radio" name="tipo_termino" id="drawer-termino-parcelado" value="parcelado" onchange="aoMudarTipoTerminoDrawer()" class="accent-blue-600">
                <span>Parcelado em X vezes</span>
              </label>
            </div>
          </div>

          <!-- Campo de Total de Parcelas (se parcelado) -->
          <div id="bloco-qtd-parcelas-drawer" class="hidden">
            <label class="block text-[10px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400 mb-1">Número de Parcelas</label>
            <div class="flex items-center gap-2">
              <input type="number" id="drawer-lanc-total-parcelas" name="total_parcelas" min="2" max="24" value="4" class="w-24 bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-800 rounded-xl px-3 py-2 text-xs font-bold text-slate-900 dark:text-white focus:ring-2 focus:ring-blue-500">
              <span class="text-xs text-slate-500">parcelas totais</span>
            </div>
          </div>

          <!-- Escopo de Aplicação se já for série existente -->
          <div id="bloco-escopo-recorrencia-drawer" class="hidden p-2.5 rounded-lg bg-blue-50/50 dark:bg-blue-950/20 border border-blue-200/50 dark:border-blue-900/40 space-y-1.5 text-xs">
            <div class="font-bold text-blue-700 dark:text-blue-300 text-[11px]">Aplicar alterações em:</div>
            <label class="flex items-center gap-2 text-slate-700 dark:text-slate-300 cursor-pointer">
              <input type="radio" name="escopo_edicao" id="drawer-escopo-somente-esta" value="somente_esta" checked class="accent-blue-600">
              <span>Somente esta ocorrência</span>
            </label>
            <label class="flex items-center gap-2 text-slate-700 dark:text-slate-300 cursor-pointer">
              <input type="radio" name="escopo_edicao" id="drawer-escopo-esta-e-proximas" value="esta_e_proximas" class="accent-blue-600">
              <span>Esta e as próximas parcelas pendentes</span>
            </label>
            <label class="flex items-center gap-2 text-slate-700 dark:text-slate-300 cursor-pointer">
              <input type="radio" name="escopo_edicao" id="drawer-escopo-toda-serie" value="toda_serie" class="accent-blue-600">
              <span>Toda a série pendente</span>
            </label>
          </div>
        </div>
      </div>
    </form>

    <!-- Rodapé Fixo com Ações -->
    <div class="p-4 sm:p-5 border-t border-slate-200 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-900/60 flex items-center justify-between gap-2 shrink-0">
      <button type="button" onclick="excluirLancamentoDoDrawer()" class="px-3.5 py-2.5 rounded-xl text-xs font-bold text-rose-600 dark:text-rose-400 hover:bg-rose-50 dark:hover:bg-rose-950/30 border border-rose-200 dark:border-rose-900/50 transition cursor-pointer flex items-center gap-1.5">
        <svg class="w-3.5 h-3.5" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="m14.74 9-.346 9m-4.788 0L9.26 9m9.968-3.21c.342.052.682.107 1.022.166m-1.022-.165L18.16 19.673a2.25 2.25 0 0 1-2.244 2.077H8.084a2.25 2.25 0 0 1-2.244-2.077L4.772 5.79m14.456 0a48.108 48.108 0 0 0-3.478-.397m-12 .562c.34-.059.68-.114 1.022-.165m0 0a48.11 48.11 0 0 1 3.478-.397m7.5 0v-.916c0-1.18-.91-2.164-2.09-2.201a51.964 51.964 0 0 0-3.32 0c-1.18.037-2.09 1.022-2.09 2.201v.916m7.5 0a48.667 48.667 0 0 0-7.5 0"/></svg>
        <span>Excluir</span>
      </button>

      <div class="flex items-center gap-2">
        <button type="button" onclick="fecharDrawerEditarLancamento()" class="px-4 py-2.5 rounded-xl text-xs font-bold text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800 transition cursor-pointer">
          Cancelar
        </button>
        <button type="button" onclick="document.getElementById('form-drawer-editar-lancamento').requestSubmit()" id="btn-salvar-drawer-lanc" class="px-5 py-2.5 rounded-xl text-xs font-bold bg-emerald-600 hover:bg-emerald-500 text-white shadow-sm transition active:scale-95 cursor-pointer flex items-center gap-1.5">
          <span>Salvar Alterações</span>
        </button>
      </div>
    </div>
  </div>
</div>
"""

pos_modal = content.find('<!-- MODAL NOVO / EDITAR LANÇAMENTO -->')
if pos_modal != -1 and 'id="drawer-editar-lancamento"' not in content:
    content = content[:pos_modal] + html_drawer + '\n' + content[pos_modal:]
    print("2. HTML do Drawer inserido com sucesso!")
else:
    print("Aviso: Drawer já existe ou modal não encontrado.")

# 3. Inserir scripts do Drawer antes do final de <script>
js_drawer = """
  // =========================================================================
  // GAVETA LATERAL (DRAWER) DE DETALHES & EDIÇÃO DE LANÇAMENTOS
  // =========================================================================
  let lancamentoAtivoDrawer = null;

  function abrirGavetaEditarLancamentoDireto(id) {
    fecharTodosMenusAcoes();
    const trigger = document.getElementById('btn-edit-trigger-' + id);
    const tr = document.getElementById('linha-tr-' + id);

    let dataObj = {};
    if (trigger) {
      dataObj = {
        id: trigger.getAttribute('data-id') || id,
        data: trigger.getAttribute('data-data') || '',
        tipo: trigger.getAttribute('data-tipo') || 'despesa',
        valor: parseFloat(trigger.getAttribute('data-valor') || '0'),
        descricao: trigger.getAttribute('data-descricao') || '',
        categoria: trigger.getAttribute('data-categoria') || 'Alimentação',
        subcategoria: trigger.getAttribute('data-subcategoria') || '',
        conta: trigger.getAttribute('data-conta') || 'Mercado Pago',
        pago: trigger.getAttribute('data-pago') === '1',
        juros: parseFloat(trigger.getAttribute('data-juros') || '0'),
        desconto: parseFloat(trigger.getAttribute('data-desconto') || '0'),
        motivo: trigger.getAttribute('data-motivo') || '',
        grupo_parcelamento: trigger.getAttribute('data-grupo-parcelamento') || '',
        titular: trigger.getAttribute('data-titular') || 'Carlos',
        ref_externa: trigger.getAttribute('data-ref-externa') || ''
      };
    } else if (tr) {
      dataObj = {
        id: tr.getAttribute('data-id') || id,
        data: tr.getAttribute('data-data-iso') || '',
        tipo: tr.getAttribute('data-tipo') || 'despesa',
        valor: parseFloat(tr.getAttribute('data-valor') || '0'),
        conta: tr.getAttribute('data-conta') || 'Mercado Pago',
        pago: tr.getAttribute('data-pago') === '1',
        ref_externa: tr.getAttribute('data-ref-externa') || ''
      };
    } else {
      dataObj = { id: id };
    }

    lancamentoAtivoDrawer = dataObj;

    document.getElementById('drawer-lanc-id').value = dataObj.id;
    document.getElementById('drawer-lanc-descricao').value = dataObj.descricao || '';

    let dataFinal = dataObj.data;
    if (dataObj.ref_externa && dataObj.ref_externa.includes('data_compra:')) {
      try {
        dataFinal = dataObj.ref_externa.split('data_compra:')[1].trim().split(' ')[0].substring(0, 10);
      } catch(e) {}
    }
    document.getElementById('drawer-lanc-data').value = dataFinal || new Date().toISOString().substring(0, 10);

    if (dataObj.tipo === 'receita') {
      document.getElementById('drawer-tipo-receita').checked = true;
    } else {
      document.getElementById('drawer-tipo-despesa').checked = true;
    }

    const valBase = (dataObj.valor - (dataObj.juros || 0) + (dataObj.desconto || 0) > 0) ? (dataObj.valor - (dataObj.juros || 0) + (dataObj.desconto || 0)) : dataObj.valor;
    document.getElementById('drawer-lanc-valor').value = valBase > 0 ? formatarValorMoeda(valBase) : '';
    document.getElementById('drawer-lanc-juros').value = (dataObj.juros || 0) > 0 ? formatarValorMoeda(dataObj.juros) : '';
    document.getElementById('drawer-lanc-desconto').value = (dataObj.desconto || 0) > 0 ? formatarValorMoeda(dataObj.desconto) : '';
    document.getElementById('drawer-lanc-motivo-ajuste').value = dataObj.motivo || '';

    popularCategoriasDrawer(dataObj.categoria || 'Alimentação', dataObj.subcategoria || '');

    const selConta = document.getElementById('drawer-lanc-conta');
    if (selConta) {
      let contaFound = false;
      for (let i = 0; i < selConta.options.length; i++) {
        if (selConta.options[i].value.toLowerCase().trim() === (dataObj.conta || '').toLowerCase().trim()) {
          selConta.selectedIndex = i;
          contaFound = true;
          break;
        }
      }
      if (!contaFound && dataObj.conta) {
        const opt = document.createElement('option');
        opt.value = dataObj.conta;
        opt.textContent = dataObj.conta;
        selConta.appendChild(opt);
        selConta.value = dataObj.conta;
      }
      aoMudarContaDrawerLancamento(selConta.value);
    }

    let resp = (dataObj.titular || 'Carlos').trim();
    if (resp.toLowerCase() === 'aparecida') resp = 'Família';
    if (!resp || resp.toLowerCase() === 'a confirmar') resp = 'Carlos';
    definirResponsavelDrawerLancamento(resp);

    document.getElementById('drawer-lanc-pago').checked = Boolean(dataObj.pago);

    const grp = dataObj.grupo_parcelamento || '';
    const RECORRENCIAS_PADRAO = ['copasa', 'cemig', 'youcine', 'wellhub', 'audible', 'claro', 'pós-graduação', 'pos-graduacao', 'internet'];
    const descLower = (dataObj.descricao || '').toLowerCase();
    const ehRecorrente = Boolean(
      (grp && (grp.startsWith('fixa_') || grp.includes('recorrente') || grp.startsWith('parc_'))) ||
      RECORRENCIAS_PADRAO.some(term => descLower.includes(term))
    );

    const chkRecorr = document.getElementById('drawer-lanc-recorrente');
    chkRecorr.checked = ehRecorrente;
    aoAlternarRecorrenciaDrawer();

    if (ehRecorrente) {
      if (grp.startsWith('parc_')) {
        document.getElementById('drawer-termino-parcelado').checked = true;
      } else {
        document.getElementById('drawer-termino-fixo').checked = true;
      }
      aoMudarTipoTerminoDrawer();

      const blocoEscopo = document.getElementById('bloco-escopo-recorrencia-drawer');
      if (blocoEscopo) {
        blocoEscopo.classList.toggle('hidden', !grp);
      }
    }

    calcularTotalFinalDrawerLancamento();

    const drawer = document.getElementById('drawer-editar-lancamento');
    const panel = document.getElementById('drawer-lanc-panel');
    drawer.classList.remove('pointer-events-none', 'opacity-0');
    drawer.classList.add('pointer-events-auto', 'opacity-100');
    panel.classList.remove('translate-x-full');
    panel.classList.add('translate-x-0');
    drawer.setAttribute('aria-hidden', 'false');

    setTimeout(() => {
      document.getElementById('drawer-lanc-descricao').focus();
    }, 100);
  }

  function fecharDrawerEditarLancamento() {
    const drawer = document.getElementById('drawer-editar-lancamento');
    const panel = document.getElementById('drawer-lanc-panel');
    if (!drawer || !panel) return;
    panel.classList.remove('translate-x-0');
    panel.classList.add('translate-x-full');
    drawer.classList.remove('opacity-100');
    drawer.classList.add('opacity-0');
    drawer.setAttribute('aria-hidden', 'true');
    setTimeout(() => {
      drawer.classList.remove('pointer-events-auto');
      drawer.classList.add('pointer-events-none');
    }, 300);
  }

  function aoClicarLinhaLancamento(event, transacaoId) {
    if (event.target.closest('button, a, input, select, .dropdown-acoes-menu, .menu-dropdown-conteudo')) {
      return;
    }
    abrirGavetaEditarLancamentoDireto(transacaoId);
  }

  function definirResponsavelDrawerLancamento(resp) {
    const input = document.getElementById('drawer-lanc-responsavel');
    if (input) input.value = resp;
    document.querySelectorAll('.btn-resp-drawer').forEach(b => {
      const r = b.getAttribute('data-resp');
      if (r === resp) {
        b.className = 'btn-resp-drawer flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-emerald-600 text-white border-emerald-600 shadow-sm';
      } else {
        b.className = 'btn-resp-drawer flex items-center justify-center p-2 rounded-xl text-xs font-semibold transition cursor-pointer bg-slate-50 dark:bg-slate-950/60 text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-800';
      }
    });
  }

  function aoMudarContaDrawerLancamento(contaValor) {
    const sel = document.getElementById('drawer-lanc-conta');
    const selectedOpt = sel.options[sel.selectedIndex];
    const tipo = selectedOpt ? selectedOpt.getAttribute('data-tipo') : '';
    const isCartao = (tipo === 'cartao') || contaValor.toLowerCase().includes('cart') || contaValor.toLowerCase().includes('inter');

    const avisoCartao = document.getElementById('drawer-aviso-migracao-cartao');
    const avisoConta = document.getElementById('drawer-aviso-conta-bancaria');
    const lblData = document.getElementById('label-drawer-data');

    if (isCartao) {
      if (avisoCartao) avisoCartao.classList.remove('hidden');
      if (avisoConta) avisoConta.classList.add('hidden');
      if (lblData) lblData.textContent = 'Data da Compra *';
    } else {
      if (avisoCartao) avisoCartao.classList.add('hidden');
      if (avisoConta) avisoConta.classList.remove('hidden');
      if (lblData) lblData.textContent = 'Data de Vencimento / Realização *';
    }
  }

  function aoAlternarRecorrenciaDrawer() {
    const chk = document.getElementById('drawer-lanc-recorrente');
    const bloco = document.getElementById('bloco-opcoes-recorrencia-drawer');
    if (bloco) {
      bloco.classList.toggle('hidden', !chk.checked);
    }
  }

  function aoMudarTipoTerminoDrawer() {
    const rParc = document.getElementById('drawer-termino-parcelado');
    const blocoQtd = document.getElementById('bloco-qtd-parcelas-drawer');
    if (blocoQtd) {
      blocoQtd.classList.toggle('hidden', !rParc.checked);
    }
  }

  function popularCategoriasDrawer(catSelecionada, subcatSelecionada) {
    const selCat = document.getElementById('drawer-lanc-categoria');
    if (!selCat) return;
    selCat.innerHTML = '';

    const categoriasKeys = Object.keys(MAPA_SUBCATEGORIAS || {});
    categoriasKeys.forEach(cat => {
      const opt = document.createElement('option');
      opt.value = cat;
      opt.textContent = cat;
      if (cat.toLowerCase() === (catSelecionada || '').toLowerCase()) {
        opt.selected = true;
      }
      selCat.appendChild(opt);
    });

    if (!Array.from(selCat.options).some(o => o.value.toLowerCase() === (catSelecionada || '').toLowerCase()) && catSelecionada) {
      const opt = document.createElement('option');
      opt.value = catSelecionada;
      opt.textContent = catSelecionada;
      opt.selected = true;
      selCat.appendChild(opt);
    }

    aoMudarCategoriaDrawer(selCat.value, subcatSelecionada);
  }

  function aoMudarCategoriaDrawer(cat, subcatPre) {
    const selSub = document.getElementById('drawer-lanc-subcategoria');
    if (!selSub) return;
    selSub.innerHTML = '';

    const subs = (MAPA_SUBCATEGORIAS && MAPA_SUBCATEGORIAS[cat]) ? MAPA_SUBCATEGORIAS[cat] : ['Geral'];
    subs.forEach(s => {
      const opt = document.createElement('option');
      opt.value = s;
      opt.textContent = s;
      if (subcatPre && s.toLowerCase() === subcatPre.toLowerCase()) {
        opt.selected = true;
      }
      selSub.appendChild(opt);
    });

    if (subcatPre && !subs.some(s => s.toLowerCase() === subcatPre.toLowerCase())) {
      const opt = document.createElement('option');
      opt.value = subcatPre;
      opt.textContent = subcatPre;
      opt.selected = true;
      selSub.appendChild(opt);
    }
  }

  function calcularTotalFinalDrawerLancamento() {
    const valBase = parseMoedaFloat(document.getElementById('drawer-lanc-valor').value);
    const juros = parseMoedaFloat(document.getElementById('drawer-lanc-juros').value);
    const desc = parseMoedaFloat(document.getElementById('drawer-lanc-desconto').value);
    const total = Math.max(0, valBase + juros - desc);
    const badge = document.getElementById('drawer-badge-valor-final');
    if (badge) {
      badge.textContent = 'Total: ' + formatarValorMoeda(total);
    }
  }

  async function salvarEdicaoLancamentoDrawer(event) {
    event.preventDefault();
    const btnSalvar = document.getElementById('btn-salvar-drawer-lanc');
    const txtOriginal = btnSalvar.innerHTML;
    btnSalvar.disabled = true;
    btnSalvar.innerHTML = '<span class="inline-block animate-spin mr-1">⏳</span> Salvando...';

    const id = document.getElementById('drawer-lanc-id').value;
    const tipo = document.querySelector('input[name="tipo"]:checked') ? document.querySelector('input[name="tipo"]:checked').value : 'despesa';
    const descricao = document.getElementById('drawer-lanc-descricao').value.trim();
    const data = document.getElementById('drawer-lanc-data').value;
    const valor = document.getElementById('drawer-lanc-valor').value;
    const juros = document.getElementById('drawer-lanc-juros').value;
    const desconto = document.getElementById('drawer-lanc-desconto').value;
    const motivo_ajuste = document.getElementById('drawer-lanc-motivo-ajuste').value;
    const categoria = document.getElementById('drawer-lanc-categoria').value;
    const subcategoria = document.getElementById('drawer-lanc-subcategoria').value;
    const conta = document.getElementById('drawer-lanc-conta').value;
    const responsavel = document.getElementById('drawer-lanc-responsavel').value;
    const pago = document.getElementById('drawer-lanc-pago').checked ? 1 : 0;
    const recorrente = document.getElementById('drawer-lanc-recorrente').checked ? 1 : 0;
    const frequencia = document.getElementById('drawer-lanc-frequencia').value;
    const tipo_termino = document.querySelector('input[name="tipo_termino"]:checked') ? document.querySelector('input[name="tipo_termino"]:checked').value : 'fixo';
    const total_parcelas = parseInt(document.getElementById('drawer-lanc-total-parcelas').value || '1', 10);
    const escopo_edicao = document.querySelector('input[name="escopo_edicao"]:checked') ? document.querySelector('input[name="escopo_edicao"]:checked').value : 'somente_esta';

    const payload = {
      id,
      tipo,
      descricao,
      data,
      valor,
      juros,
      desconto,
      motivo_ajuste,
      categoria,
      subcategoria,
      conta,
      responsavel,
      pago,
      recorrente,
      frequencia,
      tipo_termino,
      total_parcelas,
      escopo_edicao
    };

    try {
      const resp = await fetch(`/api/lancamentos/${id}/editar`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });

      const res = await resp.json();
      if (resp.ok && res.sucesso) {
        fecharDrawerEditarLancamento();
        if (typeof mostrarToast === 'function') {
          mostrarToast(res.mensagem || 'Lançamento atualizado com sucesso!', 'sucesso');
        }
        setTimeout(() => {
          window.location.reload();
        }, 300);
      } else {
        alert('Erro ao salvar: ' + (res.erro || res.detail || 'Falha ao atualizar lançamento.'));
        btnSalvar.disabled = false;
        btnSalvar.innerHTML = txtOriginal;
      }
    } catch(err) {
      alert('Erro de comunicação: ' + err.message);
      btnSalvar.disabled = false;
      btnSalvar.innerHTML = txtOriginal;
    }
  }

  function excluirLancamentoDoDrawer() {
    if (!lancamentoAtivoDrawer || !lancamentoAtivoDrawer.id) return;
    const desc = document.getElementById('drawer-lanc-descricao').value || 'Lançamento';
    fecharDrawerEditarLancamento();
    excluirLancamento(lancamentoAtivoDrawer.id, desc);
  }

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') {
      fecharDrawerEditarLancamento();
    }
  });
"""

pos_fim_script = content.rfind('</script>')
if pos_fim_script != -1 and 'function abrirGavetaEditarLancamentoDireto' not in content:
    content = content[:pos_fim_script] + js_drawer + '\n' + content[pos_fim_script:]
    print("3. JS do Drawer inserido com sucesso!")
else:
    print("Aviso: JS do Drawer já existe ou fim do script não encontrado.")

with open('templates/lancamentos.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("templates/lancamentos.html gravado com sucesso!")
