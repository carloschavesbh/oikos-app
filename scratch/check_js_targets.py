import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    text = f.read()

idx_salvar = text.find('async function salvarDespesaCartao')
print(text[idx_salvar:idx_salvar+3000])
