with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_sub = text.find('async function submeterTransacaoGlobal(')
pos_else = text.find('// Despesa ou Receita normal', pos_sub)
print(text[pos_else:pos_else+1200])
