path = "templates/cartoes.html"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

target = """<!-- DRAWER LATERAL DESLIZANTE PARA DETALHES E EDIÇÃO DE COMPRA -->
<div id="drawer-editar-compra" class="fixed inset-0 z-50 pointer-events-none transition-opacity duration-300 opacity-0">
  <!-- Backdrop Escurecido Clicável -->
  <div id="drawer-backdrop" onclick="fecharDrawerEditarCompra()" class="absolute inset-0 bg-black/60 backdrop-blur-xs transition-opacity duration-300"></div>

  <!-- Painel Lateral Deslizante -->
  <div id="drawer-panel" class="absolute top-0 right-0 h-full w-full max-w-md bg-white dark:bg-slate-900 border-l border-slate-200 dark:border-slate-800 shadow-2xl flex flex-col justify-between transform translate-x-full transition-transform duration-300 ease-in-out pointer-events-auto">"""

replacement = """<!-- DRAWER LATERAL DESLIZANTE PARA DETALHES E EDIÇÃO DE COMPRA -->
{% set is_demo_drawer = (request.query_params.get('demo_drawer') == '1' or request.query_params.get('editar_id') or request.query_params.get('editar_compra_id') or request.query_params.get('demo_drawer_juros') == '1') %}
<div id="drawer-editar-compra" class="fixed inset-0 z-50 {% if is_demo_drawer %}pointer-events-auto opacity-100{% else %}pointer-events-none transition-opacity duration-300 opacity-0{% endif %}">
  <!-- Backdrop Escurecido Clicável -->
  <div id="drawer-backdrop" onclick="fecharDrawerEditarCompra()" class="absolute inset-0 bg-black/60 backdrop-blur-xs transition-opacity duration-300"></div>

  <!-- Painel Lateral Deslizante -->
  <div id="drawer-panel" class="absolute top-0 right-0 h-full w-full max-w-md bg-white dark:bg-slate-900 border-l border-slate-200 dark:border-slate-800 shadow-2xl flex flex-col justify-between transform {% if is_demo_drawer %}translate-x-0{% else %}translate-x-full{% endif %} transition-transform duration-300 ease-in-out pointer-events-auto">"""

if target in text:
    text = text.replace(target, replacement, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print("Atualizado com sucesso!")
else:
    print("Target nao encontrado!")

