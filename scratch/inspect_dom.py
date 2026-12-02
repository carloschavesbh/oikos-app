import urllib.request
from bs4 import BeautifulSoup

url = 'http://127.0.0.1:8000/lancamentos?mes=8&ano=2026'
req = urllib.request.Request(url)
with urllib.request.urlopen(req) as resp:
    html = resp.read().decode('utf-8')

soup = BeautifulSoup(html, 'html.parser')
rows = soup.find_all('tr', class_='linha-transacao')
print(f"Total de linhas de transação: {len(rows)}")

if rows:
    first_row = rows[0]
    tds = first_row.find_all('td')
    print(f"Total de tds na primeira linha: {len(tds)}")
    last_td = tds[-1]
    print("Conteúdo da última td:")
    print(last_td.prettify())
    buttons = last_td.find_all('button')
    print(f"Total de botões na última td: {len(buttons)}")
    for b in buttons:
        print(f"  - Botão: title='{b.get('title')}', classes='{b.get('class')}'")

