# -*- coding: utf-8 -*-
import calendar
import datetime
from datetime import date
from typing import Dict, Any, List

# Regras de recorrência aprovadas com base no levantamento histórico comprovado
RECORRENCIAS_APROVADAS = [
    {
        "descricao": "Copasa - Água e Esgoto",
        "categoria": "HABITAÇÃO",
        "subcategoria": "Água e Esgoto",
        "conta": "Mercado Pago",
        "conta_id": 1,
        "dia": 1,
        "valor": 72.46
    },
    {
        "descricao": "CEMIG SIM - Energia",
        "categoria": "Energia",
        "subcategoria": "Eletricidade",
        "conta": "Mercado Pago",
        "conta_id": 1,
        "dia": 9,
        "valor": 132.92
    },
    {
        "descricao": "Cemig",
        "categoria": "HABITAÇÃO",
        "subcategoria": "Eletricidade",
        "conta": "Mercado Pago",
        "conta_id": 1,
        "dia": 27,
        "valor": 93.95
    },
    {
        "descricao": "Fatura Claro Controle Fernanda",
        "categoria": "HABITAÇÃO",
        "subcategoria": "Telefonia / Internet",
        "conta": "Mercado Pago",
        "conta_id": 1,
        "dia": 10,
        "valor": 34.36
    },
    {
        "descricao": "YouCine",
        "categoria": "Streaming",
        "subcategoria": "Assinaturas",
        "conta": "Mercado Pago",
        "conta_id": 1,
        "dia": 8,
        "valor": 24.90
    },
    {
        "descricao": "WellHub Júnior",
        "categoria": "Academia / Wellhub",
        "subcategoria": "Atividades Físicas",
        "conta": "Mercado Pago",
        "conta_id": 1,
        "dia": 13,
        "valor": 119.99
    },
    {
        "descricao": "WellHub Fernanda",
        "categoria": "Academia / Wellhub",
        "subcategoria": "Atividades Físicas",
        "conta": "Mercado Pago",
        "conta_id": 1,
        "dia": 18,
        "valor": 137.50
    },
    {
        "descricao": "Assinatura Audible",
        "categoria": "Educação",
        "subcategoria": "Cursos/Livros",
        "conta": "Mercado Pago",
        "conta_id": 1,
        "dia": 22,
        "valor": 19.90
    }
]

def materializar_recorrencias_mes(conn, ano: int, mes: int) -> int:
    """Materializa de forma idempotente as contas recorrentes aprovadas para o mês solicitado."""
    cur = conn.cursor()
    prefixo_mes = f"{ano}-{mes:02d}-"
    inseridas = 0

    for rec in RECORRENCIAS_APROVADAS:
        desc = rec["descricao"]
        # Verificar se já existe lançamento idêntico no mês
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
                    conta, conta_id, pago, status_pagamento
                ) VALUES (?, ?, ?, 'despesa', ?, ?, ?, ?, 0, 'pendente')
            """, (
                dt_str, desc, rec["valor"], rec["categoria"], rec["subcategoria"],
                rec["conta"], rec["conta_id"]
            ))
            inseridas += 1

    if inseridas > 0:
        conn.commit()
    return inseridas

