with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

# Locate where Anti-FOUC starts
pos_antifouc = text.find('<!-- Aplicação imediata de tema')
if pos_antifouc == -1:
    pos_antifouc = text.find('localStorage.getItem(\'oikos-theme\')')

# Locate where Google Fonts starts
pos_fonts = text.find('<!-- Google Fonts: Inter -->')

print(f"Anti-FOUC pos: {pos_antifouc}")
print(f"Fonts pos: {pos_fonts}")
print("\nTexto atual entre Anti-FOUC e Google Fonts:")
print(text[pos_antifouc:pos_antifouc+300])
print("...")
print(text[pos_fonts-200:pos_fonts+50])

