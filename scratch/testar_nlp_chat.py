import sqlite3
from web_app import processar_fallback_nlp, obter_caminho_banco

conn = sqlite3.connect(obter_caminho_banco())
# Test without committing to real DB (rollback after)
try:
    act, resp = processar_fallback_nlp("gastei 50 no mercado", conn)
    print("Acao:", act)
    print("Resposta:", resp)
finally:
    conn.rollback()
    conn.close()

