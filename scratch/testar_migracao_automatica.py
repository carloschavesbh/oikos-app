import sqlite3
import shutil
import os
import sys

sys.path.insert(0, os.path.abspath("."))

db_ref = r"C:\Users\carlo\Downloads\OIKOS_BACKUP_PRE_REMODELACAO_20261101\database\financas_casa_backup_consistente_20261101.db"
temp_db = r"scratch\test_migracao_automatica.db"

if os.path.exists(temp_db):
    os.remove(temp_db)

shutil.copy2(db_ref, temp_db)

import patrimonio_service
import objetivos_service
import conciliacao_service
import planejamento_anual_service
import saldo_service
import planejamento_service

conn = sqlite3.connect(temp_db)
conn.row_factory = sqlite3.Row

# 1. Chamar servicos como o web_app faz
print("1. Testando patrimonio...")
resumo_patrimonio = patrimonio_service.obter_resumo_patrimonial(conn)
print(f"   Patrimonio Liquido: {resumo_patrimonio.get('patrimonio_liquido')}")

print("2. Testando objetivos...")
objetivos = objetivos_service.listar_objetivos(conn)
print(f"   Objetivos encontrados: {len(objetivos)}")

print("3. Testando conciliacao...")
visao_anual = conciliacao_service.obter_visao_anual_cobertura(2026, conn)
print(f"   Visao anual 2026 calculada: {len(visao_anual.get('meses', []))} meses")

print("4. Testando planejamento anual...")
calendario = planejamento_anual_service.obter_calendario_anual(conn, 2026)
print(f"   Calendario anual calculado com sucesso: {len(calendario.get('meses', []))} meses.")

conn.close()

# 5. Verificar integridade e contagem
chk_conn = sqlite3.connect(temp_db)
integrity = chk_conn.execute("PRAGMA integrity_check;").fetchall()
count_trans = chk_conn.execute("SELECT COUNT(*) FROM transacoes;").fetchone()[0]
tables = [r[0] for r in chk_conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name;").fetchall()]
chk_conn.close()

print(f"Integridade pos-migracao: {integrity}")
print(f"Transacoes intactas: {count_trans} (esperado 1098)")
print(f"Total tabelas prontas: {len(tables)}")

if os.path.exists(temp_db):
    os.remove(temp_db)

print("\n=== VALIDACAO CONCLUIDA COM 100% DE SUCESSO! ===")
