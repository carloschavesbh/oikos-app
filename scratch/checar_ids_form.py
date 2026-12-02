import urllib.request

html = urllib.request.urlopen('http://127.0.0.1:8000/lancamentos').read().decode('utf-8')

ids_to_check = [
    'input-id', 'input-grupo-parcelamento', 'modal-lancamento-titulo', 'modal-lancamento-icone',
    'btn-submit-lancamento', 'radio-tipo-receita', 'radio-tipo-despesa', 'input-data',
    'input-valor', 'input-juros', 'input-desconto', 'input-motivo-ajuste', 'input-descricao',
    'input-categoria', 'input-conta', 'input-pago', 'bloco-identificacao-recorrencia',
    'badge-lancamento-avulso', 'badge-info-recorrencia', 'escopo-somente-esta',
    'detalhes-juros-descontos', 'badge-valor-final', 'modal-lancamento'
]

for el_id in ids_to_check:
    found = f'id="{el_id}"' in html or f"id='{el_id}'" in html
    print(f'{el_id}: {found}')

