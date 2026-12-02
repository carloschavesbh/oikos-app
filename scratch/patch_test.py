with open("scratch/testar_solucao_completa_cartoes.py", "r", encoding="utf-8") as f:
    text = f.read()

text = text.replace('assert "+ Despesa no Cartão" in html, "Botão \'+ Despesa no Cartão\' não encontrado em /cartoes"', 'assert "Despesa no Cartão" in html and "abrirModalDespesaCartao" in html, "Botão \'Despesa no Cartão\' não encontrado em /cartoes"')

with open("scratch/testar_solucao_completa_cartoes.py", "w", encoding="utf-8") as f:
    f.write(text)
print("Ajuste realizado!")

