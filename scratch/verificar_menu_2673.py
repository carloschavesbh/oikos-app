import urllib.request, re, sys
sys.stdout.reconfigure(encoding='utf-8')

html = urllib.request.urlopen('http://127.0.0.1:8000/lancamentos').read().decode('utf-8')

m_menu = re.search(r'id="menu-lanc-2673"[\s\S]*?</div>\s*</div>', html)
if m_menu:
    print('MENU DE 2673:\n', m_menu.group(0))

m_btn = re.search(r'id="btn-acao-2673"[\s\S]*?</button>', html)
if m_btn:
    print('\nBOTAO PRIMARIO DE 2673:\n', m_btn.group(0))

