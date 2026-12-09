import os
import sqlite3
import saldo_service
from conciliacao_service import processar_previa_importacao, registrar_lote_pendente, aplicar_lote_conciliacao
from scratch.importar_extrato_mp import CSV_TEXTO

db_path = "scratch/copia_fluxo_completo.db"
if os.path.exists(db_path):
    os.remove(db_path)

src = sqlite3.connect("financas_casa.db")
dst = sqlite3.connect(db_path)
src.backup(dst)
src.close()
dst.close()

conn = sqlite3.connect(db_path)
cur = conn.cursor()
for col_sql in [
    "ALTER TABLE transacoes ADD COLUMN id_externo TEXT",
    "ALTER TABLE lotes_importacao ADD COLUMN saldo_final REAL",
]:
    try:
        cur.execute(col_sql)
    except Exception:
        pass
cur.execute("DELETE FROM lotes_importacao")
cur.execute("DELETE FROM lote_itens_conciliacao")

cur.execute("SELECT id FROM cofrinhos WHERE LOWER(nome) = LOWER('Cofrinho da virada')")
if not cur.fetchone():
    cur.execute("INSERT INTO cofrinhos (nome, saldo_confirmado, finalidade) VALUES ('Cofrinho da virada', 3014.90, 'reserva')")
else:
    cur.execute("UPDATE cofrinhos SET saldo_confirmado = 3014.90 WHERE LOWER(nome) = LOWER('Cofrinho da virada')")
conn.commit()

saldo_antes = saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"]
cur.execute("SELECT saldo_confirmado FROM cofrinhos WHERE LOWER(nome) = LOWER('Cofrinho da virada')")
cofre_antes = cur.fetchone()[0]

# Passada 1
p1 = processar_previa_importacao(CSV_TEXTO.encode("utf-8"), "extrato_1.csv", "Mercado Pago", conn)
lote1 = registrar_lote_pendente(p1, conn)
r1 = aplicar_lote_conciliacao(lote1, [], conn)
saldo_1 = saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"]
cur.execute("SELECT saldo_confirmado FROM cofrinhos WHERE LOWER(nome) = LOWER('Cofrinho da virada')")
cofre_1 = cur.fetchone()[0]

# Passada 2 (mesmo extrato, nome diferente para não barrar por hash/nome)
p2 = processar_previa_importacao(CSV_TEXTO.encode("utf-8"), "extrato_2.csv", "Mercado Pago", conn)
lote2 = registrar_lote_pendente(p2, conn)
r2 = aplicar_lote_conciliacao(lote2, [], conn)
saldo_2 = saldo_service.calcular_saldo_conta(conn, 1)["saldo_atual"]
cur.execute("SELECT saldo_confirmado FROM cofrinhos WHERE LOWER(nome) = LOWER('Cofrinho da virada')")
cofre_2 = cur.fetchone()[0]

print(f"Passada 1: lote={lote1} resumo={r1}")
print(f"Passada 2: lote={lote2} resumo={r2}")
print(f"Saldo MP: antes={saldo_antes} | apos_1={saldo_1} | apos_2={saldo_2}")
print(f"Cofrinho da virada: antes={cofre_antes} | apos_1={cofre_1} | apos_2={cofre_2}")
conn.close()
