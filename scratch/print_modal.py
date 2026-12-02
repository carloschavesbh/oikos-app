import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/cartoes.html', 'r', encoding='utf-8') as f:
    text = f.read()

idx_m = text.find('id="modal-despesa-cartao"')
print(text[idx_m+6500:idx_m+11000])
