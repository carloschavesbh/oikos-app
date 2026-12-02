import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('templates/cartoes.html', encoding='utf-8') as f:
    text = f.read()

pos = text.find('function calcularDatasVencimentoCartao')
if pos != -1:
    print(text[pos:pos+1200])

