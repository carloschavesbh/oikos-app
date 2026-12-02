import urllib.request
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

html = urllib.request.urlopen('http://127.0.0.1:8000/lancamentos').read().decode('utf-8')

print('modal-lancamento no HTML?', 'id="modal-lancamento"' in html)
print('btn-edit-trigger-2673 no HTML?', 'btn-edit-trigger-2673' in html)

matches = re.findall(r'id="btn-edit-trigger-(\d+)"', html)
print(f'Total de btn-edit-trigger no HTML: {len(matches)}')
print(f'Primeiros 10 IDs com trigger: {matches[:10]}')

pos = html.find('2673')
if pos != -1:
    print('\nTrecho ao redor de 2673:')
    print(html[pos-100:pos+300])
else:
    print('2673 nao encontrado na pagina de lancamentos!')

m = re.search(r'<button[^>]*id="btn-edit-trigger-2673"[^>]*>', html)
if m:
    print('TAG btn-edit-trigger-2673:\n', m.group(0))

# Verificar se no menu de 2673 o onclick esta chamando abrirModalEditarLancamentoDireto(2673)
m_menu = re.search(r'id="menu-lanc-2673"[\s\S]*?</div>\s*</div>', html)
if m_menu:
    print('\nMENU DE 2673:\n', m_menu.group(0))
