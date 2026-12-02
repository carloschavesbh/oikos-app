with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_tw = text.find('html:not(.dark) .text-white')
print(text[pos_tw-50:pos_tw+300])

