with open('templates/lancamentos.html', 'r', encoding='utf-8') as f:
    lines = f.readlines()

p_start = -1
for i, l in enumerate(lines):
    if 'id="drawer-editar-lancamento"' in l:
        p_start = i
        print(f'Drawer comeca na linha {i+1}')
        break

if p_start != -1:
    for j in range(p_start, min(len(lines), p_start+350)):
        if '<!-- MODAL NOVO' in lines[j] or 'id="modal-lancamento"' in lines[j]:
            print(f'Drawer termina antes da linha {j+1}: {lines[j].strip()}')
            break

