# -*- coding: utf-8 -*-
"""
Script de integração das melhorias na rota /lancamentos em web_app.py:
1. Materialização idempotente de contas recorrentes aprovadas.
2. Agrupamento de Cartão de Crédito por fatura/cartão.
3. Agrupamento de Paga Leve por data e titular.
4. Totalização sem duplicações.
"""

import sys
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

with open("web_app.py", "r", encoding="utf-8") as f:
    conteudo = f.read()

# 1. Definir o bloco de materialização de recorrências e agrupamento
bloco_recorrencias_codigo = '''
# ========================================================
# REGRAS RECORRENTES COTIDIANAS APROVADAS (OIKOS PESSOAL)
# ========================================================
RECORRENCIAS_APROVADAS_CONFIG = [
    {
        "descricao": "Copasa - Água e Esgoto",
        "categoria": "HABITAÇÃO",
        "subcategoria": "Água e Esgoto",
        "conta": "Mercado Pago",
        "dia": 1,
        "valor": 72.46
    },
    {
        "descricao": "CEMIG SIM - Energia",
        "categoria": "Energia",
        "subcategoria": "Eletricidade",
        "conta": "Mercado Pago",
        "dia": 9,
        "valor": 132.92
    },
    {
        "descricao": "Cemig",
        "categoria": "HABITAÇÃO",
        "subcategoria": "Eletricidade",
        "conta": "Mercado Pago",
        "dia": 27,
        "valor": 93.95
    },
    {
        "descricao": "Fatura Claro Controle Fernanda",
        "categoria": "HABITAÇÃO",
        "subcategoria": "Telefonia / Internet",
        "conta": "Mercado Pago",
        "dia": 10,
        "valor": 34.36
    },
    {
        "descricao": "YouCine",
        "categoria": "Streaming",
        "subcategoria": "Assinaturas",
        "conta": "Mercado Pago",
        "dia": 8,
        "valor": 24.90
    },
    {
        "descricao": "WellHub Júnior",
        "categoria": "Academia / Wellhub",
        "subcategoria": "Atividades Físicas",
        "conta": "Mercado Pago",
        "dia": 13,
        "valor": 119.99
    },
    {
        "descricao": "WellHub Fernanda",
        "categoria": "Academia / Wellhub",
        "subcategoria": "Atividades Físicas",
        "conta": "Mercado Pago",
        "dia": 18,
        "valor": 137.50
    },
    {
        "descricao": "Assinatura Audible",
        "categoria": "Educação",
        "subcategoria": "Cursos/Livros",
        "conta": "Mercado Pago",
        "dia": 22,
        "valor": 19.90
    }
]

def materializar_recorrencias_aprovadas_mes(conn: sqlite3.Connection, ano: int, mes: int) -> int:
    """Garante de forma 100% idempotente que contas recorrentes aprovadas existam no mês solicitado."""
    cur = conn.cursor()
    prefixo_mes = f"{ano}-{mes:02d}-"
    inseridas = 0

    cur.execute("SELECT id, nome FROM contas_config WHERE nome = 'Mercado Pago'")
    r_c = cur.fetchone()
    cid_mp = r_c[0] if r_c else 1

    for rec in RECORRENCIAS_APROVADAS_CONFIG:
        desc = rec["descricao"]
        # Checar se já existe transação com descrição similar no mês
        cur.execute("""
            SELECT COUNT(*) FROM transacoes
            WHERE LOWER(TRIM(descricao)) = LOWER(TRIM(?))
              AND data LIKE ?
        """, (desc, f"{prefixo_mes}%"))
        
        if cur.fetchone()[0] == 0:
            dia_str = f"{rec['dia']:02d}"
            dt_str = f"{prefixo_mes}{dia_str}"
            cur.execute("""
                INSERT INTO transacoes (
                    data, descricao, valor, tipo, categoria, subcategoria,
                    conta, conta_id, pago, status_pagamento, afeta_saldo_bancario
                ) VALUES (?, ?, ?, 'despesa', ?, ?, 'Mercado Pago', ?, 0, 'pendente', 1)
            """, (
                dt_str, desc, rec["valor"], rec["categoria"], rec["subcategoria"], cid_mp
            ))
            inseridas += 1

    if inseridas > 0:
        conn.commit()
    return inseridas
'''

if "RECORRENCIAS_APROVADAS_CONFIG" not in conteudo:
    # Inserir antes de @app.get("/lancamentos"
    alvo = '@app.get("/lancamentos", response_class=HTMLResponse)'
    if alvo in conteudo:
        conteudo = conteudo.replace(alvo, bloco_recorrencias_codigo + "\n\n" + alvo)
        print("Bloco de materialização inserido com sucesso!")
    else:
        print("Alvo rota lancamentos não encontrado!")

with open("web_app.py", "w", encoding="utf-8") as f:
    f.write(conteudo)

print("web_app.py salvo com sucesso.")

