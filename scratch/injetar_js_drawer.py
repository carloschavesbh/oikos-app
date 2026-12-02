import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    content = f.read()

with open('scratch/aplicar_gaveta_lancamentos_html.py', 'r', encoding='utf-8') as f:
    script_content = f.read()

start_mark = 'js_drawer = """'
end_mark = '"""\n\npos_fim_script'
p1 = script_content.find(start_mark) + len(start_mark)
p2 = script_content.find(end_mark)
js_drawer = script_content[p1:p2].strip()

# Procurar onde está a definição antiga
old_pattern = """  function abrirGavetaEditarLancamentoDireto(id) {"""
if old_pattern in content:
    # Vamos achar o bloco da função até fechar }
    p_start = content.find(old_pattern)
    p_end = content.find("}", p_start) + 1 # fecha if trigger
    p_end2 = content.find("}", p_end) + 1 # fecha function
    print("Substituindo bloco antigo:", content[p_start:p_end2])
    content = content[:p_start] + js_drawer + content[p_end2:]
    with open('templates/lancamentos.html', 'w', encoding='utf-8') as f:
        f.write(content)
    print("JS completo do Drawer injetado com sucesso!")
else:
    print("Padrao antigo nao encontrado.")

