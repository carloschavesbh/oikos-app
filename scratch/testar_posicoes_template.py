import re

with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    orig = f.read()

# Vamos localizar os blocos principais
# 1. Encontrar o início do {% block content %}
start_content = orig.find('{% block content %}')
end_content = orig.rfind('{% endblock %}')

# Vamos ler a parte dos scripts originais e o formulário do modal-lancamento para mantê-los funcionando
pos_modal_lanc = orig.find('<!-- MODAL NOVO / EDITAR LANÇAMENTO -->')
pos_fim_modal_lanc = orig.find('<script>', pos_modal_lanc)

print("start_content:", start_content)
print("pos_modal_lanc:", pos_modal_lanc)
print("pos_fim_modal_lanc:", pos_fim_modal_lanc)

