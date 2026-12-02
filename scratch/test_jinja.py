from jinja2 import Template

t = Template("<span>Fatura de {{ nome_mes_ano.split(' ')[0] }}/{{ ano_selecionado }}</span>")
res = t.render(nome_mes_ano="Dezembro 2026", ano_selecionado=2026)
print(res)

