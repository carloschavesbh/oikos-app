with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_h = text.find('<header id="app-header"')
pos_h_end = text.find('</header>', pos_h)
print(text[pos_h:pos_h_end])
