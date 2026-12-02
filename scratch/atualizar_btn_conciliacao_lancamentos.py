# -*- coding: utf-8 -*-
with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    content = f.read()

target = """    <!-- Botão de Novo Lançamento -->
    <button onclick="abrirModalLancamento()" class="touch-target min-h-[44px] inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white text-xs sm:text-sm font-bold shadow-lg shadow-emerald-600/20 transition cursor-pointer self-start lg:self-auto">
      <span class="text-base font-black">+</span> Novo Lançamento
    </button>"""

replacement = """    <!-- Ações: Conciliação & Novo Lançamento -->
    <div class="flex items-center gap-2.5 self-start lg:self-auto">
      <a href="/conciliacao" class="touch-target min-h-[44px] inline-flex items-center justify-center gap-2 px-3.5 py-2.5 rounded-xl bg-slate-100 hover:bg-slate-200 dark:bg-slate-800 dark:hover:bg-slate-700 active:scale-95 text-slate-800 dark:text-slate-200 text-xs sm:text-sm font-bold border border-slate-300/80 dark:border-slate-700 shadow-sm transition cursor-pointer">
        <span>📥</span> Conciliar Extrato
      </a>
      <button onclick="abrirModalLancamento()" class="touch-target min-h-[44px] inline-flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 active:scale-95 text-white text-xs sm:text-sm font-bold shadow-lg shadow-emerald-600/20 transition cursor-pointer">
        <span class="text-base font-black">+</span> Novo Lançamento
      </button>
    </div>"""

if target in content:
    content = content.replace(target, replacement)
    print("Atualizado LF!")
elif target.replace('\n', '\r\n') in content:
    content = content.replace(target.replace('\n', '\r\n'), replacement.replace('\n', '\r\n'))
    print("Atualizado CRLF!")
else:
    print("Alvo não encontrado!")

with open('templates/lancamentos.html', 'w', encoding='utf-8') as f:
    f.write(content)

