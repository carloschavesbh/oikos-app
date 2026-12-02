with open("templates/cartoes.html", "r", encoding="utf-8") as f:
    text = f.read()

# Ajustar proporção e max-width para caber com perfeição no mobile
target_card = '<div class="w-full max-w-sm aspect-[1.58/1] rounded-2xl p-3.5 sm:p-4 shadow-md relative overflow-hidden flex flex-col justify-between border border-white/15"'
subst_card = '<div class="w-full max-w-[340px] sm:max-w-sm mx-auto lg:mx-0 aspect-[1.58/1] rounded-2xl p-3 sm:p-4 shadow-md relative overflow-hidden flex flex-col justify-between border border-white/15"'

if target_card in text:
    text = text.replace(target_card, subst_card, 1)
    print("Sucesso ajuste max-w do cartao!")
else:
    print("Aviso: target_card não encontrado.")

# Ajustar rodapé do cartão para texto compacto que nunca quebre ou vaze
target_rodape = '<p class="font-bold text-white text-[11px] sm:text-xs leading-tight whitespace-nowrap">Dia {{ "%02d"|format(crd.dia_fechamento) }} • Dia {{ "%02d"|format(crd.dia_vencimento) }}</p>'
subst_rodape = '<p class="font-bold text-white text-[10px] sm:text-xs leading-tight whitespace-nowrap">Dia {{ "%02d"|format(crd.dia_fechamento) }} • Dia {{ "%02d"|format(crd.dia_vencimento) }}</p>'

if target_rodape in text:
    text = text.replace(target_rodape, subst_rodape, 1)
    print("Sucesso ajuste texto rodape!")
else:
    print("Aviso: target_rodape não encontrado.")

# Ajustar tamanho das fontes nos cards de limite para mobile
target_limites = '<div class="grid grid-cols-3 gap-2.5 my-2">'
subst_limites = '<div class="grid grid-cols-3 gap-1.5 sm:gap-2.5 my-2">'

if target_limites in text:
    text = text.replace(target_limites, subst_limites, 1)
    print("Sucesso ajuste gap limites!")
else:
    print("Aviso: target_limites não encontrado.")

with open("templates/cartoes.html", "w", encoding="utf-8") as f:
    f.write(text)
print("templates/cartoes.html atualizado!")

