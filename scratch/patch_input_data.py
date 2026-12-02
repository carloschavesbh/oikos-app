with open("templates/base.html", "r", encoding="utf-8") as f:
    text = f.read()

target = 'id="global-input-data" required'
replacement = 'id="global-input-data" required onchange="if (typeof atualizarPreviaCartaoGlobal === \'function\') atualizarPreviaCartaoGlobal();"'

if target in text:
    text = text.replace(target, replacement, 1)
    with open("templates/base.html", "w", encoding="utf-8") as f:
        f.write(text)
    print("Sucesso onchange em global-input-data!")
else:
    print("Alvo não encontrado!")

