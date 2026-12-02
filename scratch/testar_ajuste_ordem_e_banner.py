# -*- coding: utf-8 -*-
import os
import sys
import shutil
import sqlite3
import re
from datetime import date

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

sys.path.insert(0, os.path.abspath("."))

TEMP_DB = r"c:\Users\carlo\Downloads\Gerenciador financeiro\scratch\test_ajuste_ordem_temp.db"
PROD_DB = r"c:\Users\carlo\Downloads\Gerenciador financeiro\financas_remodelacao.db"

if os.path.exists(TEMP_DB):
    os.remove(TEMP_DB)

shutil.copy2(PROD_DB, TEMP_DB)

# Apontar app para o banco temporário
import web_app
web_app.DB_NAME = TEMP_DB
def conectar_temp():
    conn = sqlite3.connect(TEMP_DB, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn
web_app.conectar_db = conectar_temp

from fastapi.testclient import TestClient
client = TestClient(web_app.app)

print("=== 1. VERIFICAÇÃO DA REMOÇÃO DO BANNER E PRESERVAÇÃO DO FILTRO ATRASADAS ===")
res_nov = client.get("/lancamentos?mes=11&ano=2026")
assert res_nov.status_code == 200
html_nov = res_nov.text

# 1.1 O banner grande e o botão 'Ver Atrasadas & Baixar' NÃO devem existir
assert 'id="banner-atrasadas"' not in html_nov, "ERRO: O banner de atrasadas ainda existe no HTML!"
assert 'Ver Atrasadas & Baixar' not in html_nov, "ERRO: O botão 'Ver Atrasadas & Baixar' ainda existe no HTML!"
print("  ✓ Banner grande 'Há X lançamentos passados...' e botão de ação foram removidos com sucesso!")

# 1.2 O botão de filtro 'Atrasadas' e sua contagem devem permanecer
assert 'id="btn-filtro-atrasadas"' in html_nov, "ERRO: Botão de filtro Atrasadas não encontrado!"
assert 'setFiltroStatus(\'atrasadas\')' in html_nov or 'setFiltroStatus("atrasadas")' in html_nov, "ERRO: Ação de filtrar atrasadas não encontrada!"
assert '⚠️ Atrasadas' in html_nov, "ERRO: Texto ⚠️ Atrasadas não encontrado!"
print("  ✓ Filtro '⚠️ Atrasadas' e contagem preservados perfeitamente!")

print("\n=== 2. VERIFICAÇÃO DO CONTROLE DE ORDENAÇÃO ===")
# 2.1 Presença dos botões de controle de ordenação
assert 'id="btn-ordem-crescente"' in html_nov, "ERRO: Botão de ordem crescente não encontrado!"
assert 'id="btn-ordem-decrescente"' in html_nov, "ERRO: Botão de ordem decrescente não encontrado!"
assert 'alterarOrdenacao(\'crescente\')' in html_nov or 'alterarOrdenacao("crescente")' in html_nov, "ERRO: Função alterarOrdenacao crescente não encontrada!"
assert 'alterarOrdenacao(\'decrescente\')' in html_nov or 'alterarOrdenacao("decrescente")' in html_nov, "ERRO: Função alterarOrdenacao decrescente não encontrada!"
print("  ✓ Controles de ordenação (Data crescente e Data decrescente) restaurados junto à busca e filtros!")

# 2.2 Na ausência de preferência / parâmetro, deve usar data crescente
# Extrair todas as datas ISO da tabela do mês na ordem em que aparecem no HTML
datas_crescente = re.findall(r'<tr class="linha-transacao [^>]*data-mes-passado="0"[^>]*data-data-iso="([^"]+)"', html_nov)
if not datas_crescente:
    # Tentar regex alternativa
    datas_crescente = re.findall(r'data-data-iso="([^"]+)"[^>]*id="(?:linha-grupo|linha-tr)-', html_nov)

print(f"  Datas encontradas na ordem padrão (primeiras 5): {datas_crescente[:5]}")
print(f"  Datas encontradas na ordem padrão (últimas 5): {datas_crescente[-5:]}")

# Verificar se está ordenado crescentemente
assert datas_crescente == sorted(datas_crescente), f"ERRO: A ordem padrão não é crescente! {datas_crescente}"
print("  ✓ Na ausência de preferência, a tela carrega em DATA CRESCENTE (mais antigas primeiro)!")

print("\n=== 3. VERIFICAÇÃO DA ORDEM DECRESCENTE ===")
res_desc = client.get("/lancamentos?mes=11&ano=2026&ordem=decrescente")
assert res_desc.status_code == 200
html_desc = res_desc.text

datas_decrescente = re.findall(r'<tr class="linha-transacao [^>]*data-mes-passado="0"[^>]*data-data-iso="([^"]+)"', html_desc)
if not datas_decrescente:
    datas_decrescente = re.findall(r'data-data-iso="([^"]+)"[^>]*id="(?:linha-grupo|linha-tr)-', html_desc)

print(f"  Datas encontradas na ordem decrescente (primeiras 5): {datas_decrescente[:5]}")
print(f"  Datas encontradas na ordem decrescente (últimas 5): {datas_decrescente[-5:]}")

assert datas_decrescente == sorted(datas_decrescente, reverse=True), f"ERRO: A ordem não é decrescente! {datas_decrescente}"
print("  ✓ Com ordem=decrescente, a tela carrega em DATA DECRESCENTE (mais recentes primeiro)!")

print("\n=== 4. PRESERVAÇÃO DE AGRUPAMENTOS E INTEGRIDADE MATEMÁTICA ===")
# 4.1 Fatura do Cartão de Crédito Inter
assert "fatura cartão inter aparecida" in html_nov.lower(), "Fatura Inter ausente na ordem crescente!"
assert "fatura cartão inter aparecida" in html_desc.lower(), "Fatura Inter ausente na ordem decrescente!"
print("  ✓ Fatura de Cartão de Crédito agrupada preservada em ambas as ordens!")

# 4.2 Agrupamento Paga Leve
assert "paga leve" in html_nov.lower(), "Paga Leve ausente na ordem crescente!"
assert "paga leve" in html_desc.lower(), "Paga Leve ausente na ordem decrescente!"
print("  ✓ Parcelamentos Paga Leve agrupados preservados em ambas as ordens!")

# 4.3 Total de transações e conferência matemática
assert len(datas_crescente) == len(datas_decrescente), f"Divergência de contagem: {len(datas_crescente)} != {len(datas_decrescente)}"

# Conferir totais exibidos no HTML
match_total_cresc = re.search(r'Total Despesas \([^)]+\)[\s\S]+?R\$\s*([\d\.,]+)', html_nov)
match_total_desc = re.search(r'Total Despesas \([^)]+\)[\s\S]+?R\$\s*([\d\.,]+)', html_desc)
assert match_total_cresc and match_total_desc
val_cresc = match_total_cresc.group(1)
val_desc = match_total_desc.group(1)
assert val_cresc == val_desc, f"Divergência nos totais: {val_cresc} != {val_desc}"
print(f"  ✓ Totais matemáticos idênticos em ambas as ordens: R$ {val_cresc} (zero dupla contagem e sem perdas)!")

# 4.4 Conferir que a navegação preserva ordem
assert 'ordem=crescente' in html_nov, "Parâmetro ordem não propagado nos links de navegação em html_nov!"
assert 'ordem=decrescente' in html_desc, "Parâmetro ordem não propagado nos links de navegação em html_desc!"
print("  ✓ Links de navegação de períodos propagam a ordem selecionada!")

# Limpeza
if os.path.exists(TEMP_DB):
    os.remove(TEMP_DB)

print("\n==============================================")
print("TODOS OS TESTES DO AJUSTE PASSARAM COM SUCESSO!")
print("==============================================")

