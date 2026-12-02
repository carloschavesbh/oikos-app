# -*- coding: utf-8 -*-
with open('templates/base.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Item Sidebar Desktop
item_sidebar = """      <!-- 3.1 CONCILIAÇÃO & EXTRATOS -->
      <div class="sidebar-nav-item relative group">
        <a href="/conciliacao" class="touch-target flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-semibold transition {% if active_tab == 'conciliacao' %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 shadow-sm shadow-emerald-500/10 font-bold{% else %}text-slate-600 hover:text-slate-950 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <span class="w-6 h-6 flex items-center justify-center text-lg shrink-0">📥</span>
          <span class="sidebar-text truncate">Conciliação & Extratos</span>
        </a>
        <div class="sidebar-tooltip absolute left-full ml-3 top-1/2 -translate-y-1/2 px-2.5 py-1 rounded-lg bg-slate-900 text-white text-xs font-bold shadow-xl border border-slate-700 whitespace-nowrap z-50 pointer-events-none">
          Conciliação & Extratos
        </div>
      </div>
"""

# Item Drawer Mobile
item_drawer = """        <a href="/conciliacao" onclick="toggleMobileDrawer(false)" class="touch-target flex items-center gap-3 px-3.5 py-3 rounded-xl text-sm font-semibold transition {% if active_tab == 'conciliacao' %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 font-bold border border-emerald-500/30{% else %}text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <span class="text-xl">📥</span>
          <span>Conciliação & Extratos</span>
        </a>
"""

# Inserção no Sidebar Desktop
alvo_sidebar = """      <!-- 3. LANÇAMENTOS -->
      <div class="sidebar-nav-item relative group">
        <a href="/lancamentos" class="touch-target flex items-center gap-3 px-3 py-2.5 rounded-xl text-xs font-semibold transition {% if active_tab == 'lancamentos' %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 border border-emerald-500/30 shadow-sm shadow-emerald-500/10 font-bold{% else %}text-slate-600 hover:text-slate-950 dark:text-slate-400 dark:hover:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <span class="w-6 h-6 flex items-center justify-center text-lg shrink-0">📋</span>
          <span class="sidebar-text truncate">Lançamentos</span>
        </a>
        <div class="sidebar-tooltip absolute left-full ml-3 top-1/2 -translate-y-1/2 px-2.5 py-1 rounded-lg bg-slate-900 text-white text-xs font-bold shadow-xl border border-slate-700 whitespace-nowrap z-50 pointer-events-none">
          Lançamentos
        </div>
      </div>"""

alvo_drawer = """        <a href="/lancamentos" onclick="toggleMobileDrawer(false)" class="touch-target flex items-center gap-3 px-3.5 py-3 rounded-xl text-sm font-semibold transition {% if active_tab == 'lancamentos' %}bg-emerald-500/15 text-emerald-600 dark:text-emerald-400 font-bold border border-emerald-500/30{% else %}text-slate-700 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800/60{% endif %}">
          <span class="text-xl">📋</span>
          <span>Lançamentos</span>
        </a>"""

if "href=\"/conciliacao\"" not in content:
    if alvo_sidebar in content:
        content = content.replace(alvo_sidebar, alvo_sidebar + "\n\n" + item_sidebar)
        print("Sidebar atualizado com sucesso!")
    elif alvo_sidebar.replace('\n', '\r\n') in content:
        content = content.replace(alvo_sidebar.replace('\n', '\r\n'), alvo_sidebar.replace('\n', '\r\n') + "\r\n\r\n" + item_sidebar.replace('\n', '\r\n'))
        print("Sidebar atualizado com sucesso (CRLF)!")
    else:
        print("Alvo sidebar não encontrado!")

    if alvo_drawer in content:
        content = content.replace(alvo_drawer, alvo_drawer + "\n" + item_drawer)
        print("Drawer mobile atualizado com sucesso!")
    elif alvo_drawer.replace('\n', '\r\n') in content:
        content = content.replace(alvo_drawer.replace('\n', '\r\n'), alvo_drawer.replace('\n', '\r\n') + "\r\n" + item_drawer.replace('\n', '\r\n'))
        print("Drawer mobile atualizado com sucesso (CRLF)!")
    else:
        print("Alvo drawer não encontrado!")

    with open('templates/base.html', 'w', encoding='utf-8') as f:
        f.write(content)
else:
    print("Link /conciliacao já existe em base.html")

