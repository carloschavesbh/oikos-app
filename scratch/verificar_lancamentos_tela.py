import urllib.request
import re

req = urllib.request.Request('http://127.0.0.1:8000/lancamentos?mes=11&ano=2026')
with urllib.request.urlopen(req) as resp:
    html = resp.read().decode('utf-8')

m_saldo = re.search(r'id="valor-saldo-atual-disponivel"[^>]*>\s*([^<\n\r]+)', html)
saldo_str = m_saldo.group(1).strip() if m_saldo else 'N/A'
print('Saldo no card da tela Lançamentos:', saldo_str)
print('Unimed Mensalidades na tela:', 'Unimed Mensalidades (Titular + Dependentes)' in html)
print('Unimed Coparticipações na tela:', 'Unimed Coparticipações (Titular + Dependente B)' in html)
print('Crediserv Empréstimo 2 na tela:', 'Crediserv BH - Empréstimo 2' in html)
print('Crediserv Capital Social na tela:', 'Crediserv BH - Capital Social (Sicoob)' in html)
print('Salário Fernanda PBH ajustado na tela:', 'Salário Fernanda PBH (Bruto Líquido de Previdência)' in html)

