import sys, os, traceback
sys.path.insert(0, os.path.abspath("."))
from fastapi.testclient import TestClient
from web_app import app

client = TestClient(app, raise_server_exceptions=True)
try:
    resp = client.get("/cartoes")
    print("Status:", resp.status_code)
except Exception as e:
    traceback.print_exc()
