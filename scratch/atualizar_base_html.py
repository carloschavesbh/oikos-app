# -*- coding: utf-8 -*-
"""
Adiciona o item '🎯 Objetivos' na navegação do base.html (sidebar desktop e mobile drawer)
preservando todas as outras opções de menu intactas.
"""

def main():
    with open('templates/base.html', 'r', encoding='utf-8') as f:
        content = f.read()

    novo_item_desktop = '''      <!-- 8. MISSÕES & METAS -->
      <div class="sidebar-nav-item relative group">
        <a href="/missoes" class="touch-target flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-semibold transition {% if active_tab == 'missoes' %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 shadow-sm shadow-emerald-500/10 font-bold{% else %}text-slate-600 hover:text-slate-950 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <span class="w-6 h-6 flex items-center justify-center text-lg shrink-0">🎯</span>
          <span class="sidebar-text truncate">Missões & Metas</span>
        </a>
        <div class="sidebar-tooltip absolute left-full ml-3 top-1/2 -translate-y-1/2 px-2.5 py-1 rounded-lg bg-slate-900 text-white text-xs font-bold shadow-xl border border-slate-700 whitespace-nowrap z-50 pointer-events-none">
          Missões & Metas
        </div>
      </div>

      <!-- 8.1 OBJETIVOS -->
      <div class="sidebar-nav-item relative group">
        <a href="/objetivos" class="touch-target flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-semibold transition {% if active_tab == 'objetivos' %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 shadow-sm shadow-emerald-500/10 font-bold{% else %}text-slate-600 hover:text-slate-950 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <span class="w-6 h-6 flex items-center justify-center text-lg shrink-0">🚩</span>
          <span class="sidebar-text truncate">Objetivos</span>
        </a>
        <div class="sidebar-tooltip absolute left-full ml-3 top-1/2 -translate-y-1/2 px-2.5 py-1 rounded-lg bg-slate-900 text-white text-xs font-bold shadow-xl border border-slate-700 whitespace-nowrap z-50 pointer-events-none">
          Objetivos
        </div>
      </div>'''

    target_desktop = '''      <!-- 8. MISSÕES & METAS -->
      <div class="sidebar-nav-item relative group">
        <a href="/missoes" class="touch-target flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-semibold transition {% if active_tab == 'missoes' %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 shadow-sm shadow-emerald-500/10 font-bold{% else %}text-slate-600 hover:text-slate-950 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <span class="w-6 h-6 flex items-center justify-center text-lg shrink-0">🎯</span>
          <span class="sidebar-text truncate">Missões & Metas</span>
        </a>
        <div class="sidebar-tooltip absolute left-full ml-3 top-1/2 -translate-y-1/2 px-2.5 py-1 rounded-lg bg-slate-900 text-white text-xs font-bold shadow-xl border border-slate-700 whitespace-nowrap z-50 pointer-events-none">
          Missões & Metas
        </div>
      </div>'''

    novo_item_mobile = '''        <a href="/missoes" onclick="toggleMobileDrawer(false)" class="touch-target flex items-center gap-3 px-3.5 py-3 rounded-xl text-sm font-semibold transition {% if active_tab == 'missoes' %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 font-bold border border-emerald-500/30{% else %}text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <span class="text-xl">🎯</span>
          <span>Missões & Metas</span>
        </a>
        <a href="/objetivos" onclick="toggleMobileDrawer(false)" class="touch-target flex items-center gap-3 px-3.5 py-3 rounded-xl text-sm font-semibold transition {% if active_tab == 'objetivos' %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 font-bold border border-emerald-500/30{% else %}text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <span class="text-xl">🚩</span>
          <span>Objetivos</span>
        </a>'''

    target_mobile = '''        <a href="/missoes" onclick="toggleMobileDrawer(false)" class="touch-target flex items-center gap-3 px-3.5 py-3 rounded-xl text-sm font-semibold transition {% if active_tab == 'missoes' %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 font-bold border border-emerald-500/30{% else %}text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <span class="text-xl">🎯</span>
          <span>Missões & Metas</span>
        </a>'''

    assert target_desktop in content, "Target desktop não encontrado em base.html"
    content = content.replace(target_desktop, novo_item_desktop, 1)

    assert target_mobile in content, "Target mobile não encontrado em base.html"
    content = content.replace(target_mobile, novo_item_mobile, 1)

    with open('templates/base.html', 'w', encoding='utf-8') as f:
        f.write(content)

    print("base.html atualizado com a aba Objetivos!")

if __name__ == '__main__':
    main()

