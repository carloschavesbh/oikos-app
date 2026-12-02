with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_html = text.find('id="modal-transacao-global"')
pos_cat_html = text.find('id="global-select-categoria"', pos_html)
print(repr(text[pos_cat_html-180:pos_cat_html+400]))

pos_cartao_sub_html = text.find('id="global-cartao-subcategoria"', pos_html)
print(repr(text[pos_cartao_sub_html-450:pos_cartao_sub_html+150]))
