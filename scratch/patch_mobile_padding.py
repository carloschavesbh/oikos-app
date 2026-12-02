with open("templates/base.html", "r", encoding="utf-8") as f:
    text = f.read()

target = """    @media (max-width: 767px) {
      #app-sidebar {
        display: none !important;
      }
      #main-wrapper {
        padding-left: 0 !important;
      }
    }"""

subst = """    @media (max-width: 767px) {
      #app-sidebar {
        display: none !important;
      }
      #main-wrapper,
      html.sidebar-collapsed #main-wrapper {
        padding-left: 0 !important;
      }
    }"""

if target in text:
    text = text.replace(target, subst, 1)
    with open("templates/base.html", "w", encoding="utf-8") as f:
        f.write(text)
    print("Sucesso ajuste padding-left mobile base.html!")
else:
    print("Aviso: target não encontrado!")

