with open('templates/cartoes.html', 'rb') as f:
    raw = f.read()

content = raw.decode('utf-8').replace('\r\n', '\n')

old_line = '<div id="modal-pagar-fatura-cartao" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs hidden transition-opacity">'
new_line = '<div id="modal-pagar-fatura-cartao" class="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-xs {% if request.query_params.get(\'demo_modal_pagar_fatura\') != \'1\' %}hidden{% endif %} transition-opacity">'

assert old_line in content, "old_line não encontrada"
content = content.replace(old_line, new_line, 1)

with open('templates/cartoes.html', 'wb') as f:
    f.write(content.encode('utf-8'))

print("Modal atualizado com renderização garantida para screenshot!")

