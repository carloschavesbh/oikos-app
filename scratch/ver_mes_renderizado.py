import urllib.request
import re

req1 = urllib.request.urlopen('http://127.0.0.1:8000/cartoes')
html1 = req1.read().decode('utf-8')

for line in html1.splitlines():
    if '📅' in line or 'Fatura' in line and '2026' in line:
        print(line.strip())

