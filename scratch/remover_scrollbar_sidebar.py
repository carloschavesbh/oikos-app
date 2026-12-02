# -*- coding: utf-8 -*-
with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

# 1. Ajuste do nav da sidebar para overflow-x-hidden e sem custom-scroll
target_nav = '<nav class="flex-1 py-4 px-2 space-y-1 overflow-y-auto custom-scroll" aria-label="Rotinas Diárias">'
replacement_nav = '<nav class="flex-1 py-4 px-2 space-y-1 overflow-y-auto overflow-x-hidden" aria-label="Rotinas Diárias">'

assert target_nav in text, "target_nav nao encontrado"
text = text.replace(target_nav, replacement_nav)

# 2. Adicionar regra CSS para eliminar qualquer scrollbar dentro do #app-sidebar nav
target_css = """    html:not(.dark) #app-sidebar {
      background-color: #f8fafc !important; /* idêntico ao fundo bg-slate-50 */
      border: none !important;
      border-right: none !important;
      box-shadow: none !important;
    }"""

replacement_css = """    html:not(.dark) #app-sidebar {
      background-color: #f8fafc !important; /* idêntico ao fundo bg-slate-50 */
      border: none !important;
      border-right: none !important;
      box-shadow: none !important;
    }

    #app-sidebar nav {
      overflow-x: hidden !important;
      scrollbar-width: none !important;
      -ms-overflow-style: none !important;
    }
    #app-sidebar nav::-webkit-scrollbar {
      display: none !important;
      width: 0 !important;
      height: 0 !important;
    }"""

assert target_css in text, "target_css nao encontrado"
text = text.replace(target_css, replacement_css)

with open('templates/base.html', 'w', encoding='utf-8') as f:
    f.write(text)

print("base.html atualizado: scrollbar do sidebar removida com sucesso!")

