with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    c = f.read()

for line in c.splitlines():
    if 'modal-editar-cartao' in line or 'abrirModalEditarCartao' in line or 'PUT' in line or '/api/cartoes/' in line or 'input-edit-cartao-cor' in line:
        print(line[:120])

