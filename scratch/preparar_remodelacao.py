import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    orig = f.read()

# 1. Encontrar pontos de ancoragem em templates/lancamentos.html
idx_content = orig.find('{% block content %}')
idx_fim_block = orig.rfind('{% endblock %}')

# Vamos salvar um backup do template
with open('templates/lancamentos.html.bak_organizze', 'w', encoding='utf-8') as f:
    f.write(orig)

print("Pontos de ancoragem localizados. Criando versao completa...")

