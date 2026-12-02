# -*- coding: utf-8 -*-
import sqlite3

conn = sqlite3.connect("financas_remodelacao.db")
c = conn.cursor()
trs = c.execute("SELECT id, descricao, valor FROM transacoes WHERE descricao LIKE '%Teste%'").fetchall()
abs_t = c.execute("SELECT id, posto, valor_pago FROM veiculo_abastecimentos WHERE posto LIKE '%Teste%'").fetchall()
print(f"Transações Teste: {trs}")
print(f"Abastecimentos Teste: {abs_t}")

# Se sobrou a transação da primeira tentativa do teste (quando deu erro antes da exclusão), limpa:
if trs:
    c.execute("DELETE FROM transacoes WHERE descricao LIKE '%Teste%'")
    conn.commit()
    print("Transações de teste limpas!")
if abs_t:
    c.execute("DELETE FROM veiculo_abastecimentos WHERE posto LIKE '%Teste%'")
    conn.commit()
    print("Abastecimentos de teste limpos!")

conn.close()

