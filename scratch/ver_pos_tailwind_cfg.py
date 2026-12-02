with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

pos_cfg = text.find('tailwind.config')
print("Trecho ao redor de tailwind.config:")
print(text[max(0, pos_cfg-200):min(len(text), pos_cfg+400)])

