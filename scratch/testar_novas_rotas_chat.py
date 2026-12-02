import sys
sys.path.insert(0, ".")
sys.stdout.reconfigure(encoding="utf-8")
import json
import sqlite3
import urllib.request

def test_query(msg):
    req = urllib.request.Request(
        "http://127.0.0.1:8000/api/chat",
        data=json.dumps({"mensagem": msg}).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(req, timeout=8) as resp:
        res = json.loads(resp.read().decode("utf-8"))
        print(f"=== Msg: '{msg}' ===")
        print("Sucesso:", res.get("sucesso"))
        print("Modo:", res.get("modo"))
        print("Acao:", res.get("acao"))
        print("Resposta:", res.get("resposta"))
        print()

print("--- TESTES DE BACKEND /api/chat ---")
test_query("qual meu saldo")
test_query("gastei 45 no mercado no dinheiro")
test_query("olá, como você funciona?")
test_query("")
