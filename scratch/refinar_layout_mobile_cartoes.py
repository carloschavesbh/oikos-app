with open("templates/cartoes.html", "r", encoding="utf-8") as f:
    text = f.read()

# 1. Container topo do bloco de limites
target_header_limites = '''        <!-- Topo com título e botões discretos Editar / Excluir no canto direito -->
        <div class="flex items-center justify-between gap-2">
          <div class="flex items-center gap-2 min-w-0">
            <h2 class="text-[11px] font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 flex items-center gap-1.5 truncate">
              <span>📊</span> Limites & Fatura
            </h2>
            <span class="text-[10px] px-2 py-0.5 rounded-full font-semibold bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 border border-slate-200 dark:border-slate-700/80 shrink-0">
              Fech. dia {{ "%02d"|format(crd.dia_fechamento) }} • Venc. dia {{ "%02d"|format(crd.dia_vencimento) }}
            </span>
          </div>

          <!-- Botões discretos de Nova Despesa, Editar e Excluir -->
          <div class="flex items-center gap-1.5 shrink-0">'''

subst_header_limites = '''        <!-- Topo com título e botões discretos no canto direito -->
        <div class="flex flex-wrap items-center justify-between gap-2 pb-1 sm:pb-0">
          <div class="flex flex-wrap items-center gap-1.5 min-w-0">
            <h2 class="text-[11px] font-bold uppercase tracking-wider text-slate-700 dark:text-slate-300 flex items-center gap-1.5">
              <span>📊</span> Limites & Fatura
            </h2>
            <span class="text-[10px] px-2 py-0.5 rounded-full font-semibold bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-400 border border-slate-200 dark:border-slate-700/80">
              Fech. dia {{ "%02d"|format(crd.dia_fechamento) }} • Venc. dia {{ "%02d"|format(crd.dia_vencimento) }}
            </span>
          </div>

          <!-- Botões discretos de Nova Despesa, Editar e Excluir -->
          <div class="flex items-center gap-1.5 shrink-0">'''

if target_header_limites in text:
    text = text.replace(target_header_limites, subst_header_limites, 1)
    print("Sucesso header limites!")
else:
    print("Aviso: target_header_limites não encontrado.")

# 2. Container geral do cartão
target_cartao_wrap = '<div class="lg:col-span-4 flex items-center justify-center">'
subst_cartao_wrap = '<div class="lg:col-span-4 flex items-center justify-center w-full min-w-0">'

if target_cartao_wrap in text:
    text = text.replace(target_cartao_wrap, subst_cartao_wrap, 1)
    print("Sucesso cartao wrap!")
else:
    print("Aviso: target_cartao_wrap não encontrado.")

with open("templates/cartoes.html", "w", encoding="utf-8") as f:
    f.write(text)
print("templates/cartoes.html atualizado!")

