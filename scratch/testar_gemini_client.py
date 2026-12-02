# -*- coding: utf-8 -*-
import os
from google import genai
from google.genai import types

api_key = os.environ.get("GEMINI_API_KEY") or "AQ.Ab8RN6LEqt1vtNMt6G4zuvVHh5m5fZEj6szuYf7hQUnz4zUQsg"
client = genai.Client(api_key=api_key)

print("Testando chamada ao Gemini com google.genai...")
try:
    resp = client.models.generate_content(
        model="gemini-2.5-flash",
        contents="Paguei 89 de luz hoje no Mercado Pago",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            system_instruction="Extraia os dados da transação em JSON: tipo, descricao, valor, data (YYYY-MM-DD), categoria_sugerida, conta_sugerida. Hoje é 2026-11-04."
        )
    )
    print("Sucesso! Resposta:")
    print(resp.text)
except Exception as e:
    print("Erro:", type(e), e)

