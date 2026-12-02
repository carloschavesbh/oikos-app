# -*- coding: utf-8 -*-
"""
Atualiza registros existentes de abastecimento no banco de dados SQLite:
- Descrição limpa: 'Abastecimento - Etanol' ou 'Abastecimento'
- Categoria Pai: 'Veículo (Trabalho)'
- Subcategoria: 'Combustível'
"""
import sqlite3

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

# 1. Atualizar registros específicos de Novembro/2026
# ID 2651: Abastecimento de 01/11
cur.execute("""
    UPDATE transacoes 
    SET descricao = 'Abastecimento - Etanol',
        categoria = 'Veículo (Trabalho)',
        subcategoria = 'Combustível'
    WHERE id = 2651
""")

# ID 2708: Abastecimento de 02/11
cur.execute("""
    UPDATE transacoes 
    SET descricao = 'Abastecimento - Etanol',
        categoria = 'Veículo (Trabalho)',
        subcategoria = 'Combustível'
    WHERE id = 2708
""")

# ID 2769: Posto Calango Tango
cur.execute("""
    UPDATE transacoes 
    SET categoria = 'Veículo (Trabalho)',
        subcategoria = 'Combustível'
    WHERE id = 2769
""")

# 2. Atualizar qualquer outro abastecimento com litragem concatenada na descrição
cur.execute("""
    SELECT id, descricao, categoria, subcategoria FROM transacoes
    WHERE descricao LIKE 'Abastecimento%' OR categoria LIKE '%Combustível%'
""")
rows = cur.fetchall()
print(f"Total de registros de abastecimento/combustível encontrados: {len(rows)}")

for r in rows:
    tid, desc, cat, subcat = r
    nova_desc = desc
    nova_cat = 'Veículo (Trabalho)' if cat in ('Combustível (Trabalho)', 'Combustível') else cat
    nova_subcat = subcat if (subcat and subcat.strip()) else 'Combustível'

    if 'abastecimento' in desc.lower():
        if 'etanol' in desc.lower():
            nova_desc = 'Abastecimento - Etanol'
        elif 'gasolina' in desc.lower():
            nova_desc = 'Abastecimento - Gasolina'
        else:
            nova_desc = 'Abastecimento'

    cur.execute("""
        UPDATE transacoes 
        SET descricao = ?, categoria = ?, subcategoria = ?
        WHERE id = ?
    """, (nova_desc, nova_cat, nova_subcat, tid))

conn.commit()

# Verificar registros de Novembro após a atualização
cur.execute("""
    SELECT id, data, descricao, categoria, subcategoria, valor, desconto
    FROM transacoes
    WHERE data LIKE '2026-11%' AND (descricao LIKE '%abastec%' OR categoria LIKE '%veículo%' OR subcategoria LIKE '%combust%')
""")
print("\nRegistros de Novembro/2026 atualizados:")
for r in cur.fetchall():
    print(r)

conn.close()
print("\nLimpeza no banco SQLite concluída com sucesso!")

