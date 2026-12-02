# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.abspath("."))

import sqlite3
import patrimonio_service

conn = sqlite3.connect("financas_remodelacao.db")
res = patrimonio_service.obter_resumo_patrimonial(conn)

print("--- VALORES ATUAIS NO BANCO ANTES DA CORREÇÃO ---")
print(f"Total Ativos: R$ {res['total_ativos']:.2f}")
print(f"  - Bens Físicos: R$ {res['total_bens']:.2f}")
print(f"  - Caixa e Contas: R$ {res['saldo_caixa']:.2f}")
print(f"  - Cofrinhos (informativo, não somado): R$ {res['total_reservas_cofrinhos']:.2f}")
print(f"Total Passivos: R$ {res['total_passivos']:.2f}")
print(f"  - Dívidas Formais: R$ {res['total_dividas_formais']:.2f}")
print(f"  - Cartões de Crédito: R$ {res['total_cartao']:.2f}")
print(f"  - Paga Leve: R$ {res['total_pagaleve']:.2f}")
print(f"  - Outros Parcelamentos: R$ {res['total_outros_parc']:.2f}")
print(f"Patrimônio Líquido: R$ {res['patrimonio_liquido']:.2f}")

print("\n--- ITENS DE OUTROS PARCELAMENTOS ATUAIS ---")
for it in res["transacoes_outros_parc"]:
    print(f"  {it['descricao']} ({it['data']}) -> R$ {it['valor']:.2f}")

conn.close()
