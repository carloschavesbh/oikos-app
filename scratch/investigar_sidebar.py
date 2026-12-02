with open('templates/base.html.bak_organizze', 'r', encoding='utf-8', errors='ignore') as f:
    text = f.read()

pos_drive = text.find('/drive')
if pos_drive != -1:
    print(text[pos_drive-200:pos_drive+400])
else:
    pos_drive2 = text.find('Oikos Drive')
    if pos_drive2 != -1:
        print(text[pos_drive2-200:pos_drive2+400])
