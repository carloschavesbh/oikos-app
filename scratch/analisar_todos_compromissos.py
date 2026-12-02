# -*- coding: utf-8 -*-
import os
import re
import glob
import sqlite3
from pypdf import PdfReader

# 1. Analisar banco de dados atual
conn = sqlite3.connect("financas_remodelacao.db")
cur = conn.cursor()

def buscar_db(padroes):
    resultados = []
    for p in padroes:
        cur.execute("""
            SELECT id, data, descricao, valor, tipo, categoria, subcategoria, pago, status_pagamento, grupo_parcelamento, numero_parcela, total_parcelas_compra
            FROM transacoes
            WHERE descricao LIKE ?
            ORDER BY data ASC
        """, (f"%{p}%",))
        resultados.extend(cur.fetchall())
    # deduplicar por id
    vistos = set()
    unicos = []
    for r in resultados:
        if r[0] not in vistos:
            vistos.add(r[0])
            unicos.append(r)
    unicos.sort(key=lambda x: x[1])
    return unicos

itens_interesse = {
    "Copasa": ["Copasa"],
    "CEMIG SIM": ["CEMIG SIM", "Cemig Sim"],
    "Cemig": ["Cemig"],
    "Claro Fernanda": ["Claro Controle", "Claro Fernanda", "Controle Fernanda"],
    "Claro Carlos": ["Claro Carlos", "Claro Móvel Carlos", "Claro Movel Carlos"],
    "Pós-graduação Fernanda": ["Pós-graduação", "Pos-graduacao", "Pós graduação", "Faculdade Fernanda"],
    "YouCine": ["YouCine", "Youcine"],
    "Wellhub Carlos": ["WellHub Júnior", "Wellhub Carlos", "WellHub Junior", "Wellhub Junior"],
    "Wellhub Fernanda": ["WellHub Fernanda", "Wellhub Fernanda", "WellHub - Fernanda"],
    "Audible": ["Audible"],
    "Plano Médico (Unimed)": ["Plano de Saúde", "Plano de Saude", "Unimed", "Saúde Família", "Saude Familia"],
    "Plano Odontológico": ["Odonto", "Planos Odontológicos", "Planos Odontologicos"],
    "CrediServ Capital Social": ["Capital Social", "Crediserv Capital", "CrediServ Capital", "CrediServ - Capital"],
    "CrediServ Empréstimo 2": ["Crediserv - Empréstimo 2", "Crediserv - Emprestimo 2", "Empréstimo 2", "Emprestimo 2"],
    "Acordo BV": ["Acordo BV", "BV"],
}

print("=== REGISTROS NO BANCO DE DADOS ATUAL (financas_remodelacao.db) ===")
for nome, pads in itens_interesse.items():
    regs = buscar_db(pads)
    # Se for Cemig, filtrar para não pegar CEMIG SIM
    if nome == "Cemig":
        regs = [r for r in regs if "SIM" not in r[2].upper()]
    elif nome == "Claro Fernanda":
        regs = [r for r in regs if "CARLOS" not in r[2].upper()]
    elif nome == "Plano Médico (Unimed)":
        regs = [r for r in regs if "ODONTO" not in r[2].upper()]

    datas = [r[1] for r in regs]
    ultimo = regs[-1] if regs else None
    meses_cad = sorted(list(set(d[:7] for d in datas)))
    print(f"\n--- {nome} ---")
    print(f"Total encontrados: {len(regs)} | Meses cadastrados: {meses_cad}")
    if ultimo:
        print(f"Último: {ultimo[1]} | {ultimo[2]} | R$ {ultimo[3]:.2f} | Pago: {ultimo[7]} ({ultimo[8]}) | Grp: {ultimo[9]} | Parc: {ultimo[10]}/{ultimo[11]}")

conn.close()

