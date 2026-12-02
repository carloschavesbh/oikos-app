import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Linha atrasada: adicionar onclick e cursor-pointer
old_tr_passada = '<tr class="linha-transacao linha-transacao-passada bg-amber-500/5 hover:bg-amber-500/15 transition group border-l-2 border-l-rose-500"'
new_tr_passada = '<tr class="linha-transacao linha-transacao-passada cursor-pointer bg-amber-500/5 hover:bg-amber-500/15 transition group border-l-2 border-l-rose-500" onclick="aoClicarLinhaLancamento(event, {{ t.id }})"'

if old_tr_passada in content:
    content = content.replace(old_tr_passada, new_tr_passada, 1)
    print("1. tr atrasada atualizada com click e cursor-pointer!")
else:
    print("Aviso: old_tr_passada não encontrado!")

# 2. Linha normal: adicionar onclick e cursor-pointer
old_tr_normal = '<tr class="linha-transacao hover:bg-slate-50 dark:hover:bg-slate-800/30 transition group"'
new_tr_normal = '<tr class="linha-transacao cursor-pointer hover:bg-slate-50 dark:hover:bg-slate-800/30 transition group" onclick="aoClicarLinhaLancamento(event, {{ t.id }})"'

if old_tr_normal in content:
    content = content.replace(old_tr_normal, new_tr_normal, 1)
    print("2. tr normal atualizada com click e cursor-pointer!")
else:
    print("Aviso: old_tr_normal não encontrado!")

# 3. Adicionar data-ref-externa nas linhas
content = content.replace(
    'data-id="{{ t.id }}"\n              data-is-grupo="0"',
    'data-id="{{ t.id }}"\n              data-is-grupo="0"\n              data-ref-externa="{{ t.ref_externa }}"'
)
print("3. data-ref-externa adicionado nas linhas!")

with open('templates/lancamentos.html', 'w', encoding='utf-8') as f:
    f.write(content)

print("templates/lancamentos.html gravado com sucesso!")

