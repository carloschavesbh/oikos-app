with open("templates/index.html", "r", encoding="utf-8") as f:
    c = f.read()

c = c.replace("d.resumo_patrimonio.ativos.total", "d.resumo_patrimonio.total_ativos")
c = c.replace("d.resumo_patrimonio.passivos.total", "d.resumo_patrimonio.total_passivos")

with open("templates/index.html", "w", encoding="utf-8") as f:
    f.write(c)

print("Ajustadas chaves total_ativos e total_passivos!")

