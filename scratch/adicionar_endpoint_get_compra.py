path = "web_app.py"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

target = """@app.post("/api/cartoes/compras/editar")
@app.post("/api/cartoes/compras/{compra_id}/editar")"""

replacement = """@app.get("/api/cartoes/compras/{compra_id}")
@app.get("/api/transacoes/{compra_id}")
async def api_cartoes_compra_obter(compra_id: int):
    \"\"\"Retorna os dados detalhados de uma compra para preencher o drawer de edição.\"\"\"
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute(\"\"\"
            SELECT id, descricao, valor, data, data_compra, categoria, subcategoria,
                   responsavel, titular, conta, juros, grupo_parcelamento,
                   numero_parcela, total_parcelas_compra, pago
            FROM transacoes
            WHERE id = ?
        \"\"\", (compra_id,))
        row = cur.fetchone()
        if not row:
            return JSONResponse(status_code=404, content={"sucesso": False, "erro": "Compra não encontrada."})

        valor_total = float(row["valor"] or 0.0)
        juros = float(row["juros"] or 0.0)
        valor_base = round(valor_total - juros, 2) if (juros > 0 and valor_total > juros) else valor_total

        data_item = {
            "id": row["id"],
            "descricao": row["descricao"],
            "descricao_limpa": row["descricao"],
            "valor": valor_base,
            "valor_base": valor_base,
            "juros": juros,
            "total_fatura": round(valor_base + juros, 2),
            "data": row["data"],
            "data_vencimento": row["data"],
            "data_compra": row["data_compra"] or row["data"],
            "categoria": row["categoria"] or "",
            "subcategoria": row["subcategoria"] or "",
            "responsavel": row["responsavel"] or row["titular"] or "Carlos",
            "titular": row["titular"] or row["responsavel"] or "Carlos",
            "conta": row["conta"] or "",
            "grupo_parcelamento": row["grupo_parcelamento"] or "",
            "numero_parcela": row["numero_parcela"],
            "total_parcelas_compra": row["total_parcelas_compra"],
            "pago": row["pago"],
            "sucesso": True
        }
        return JSONResponse(data_item)
    except Exception as e:
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/cartoes/compras/editar")
@app.post("/api/cartoes/compras/{compra_id}/editar")"""

if target in text:
    text = text.replace(target, replacement, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print("Endpoint GET /api/cartoes/compras/{compra_id} adicionado com sucesso!")
else:
    print("Target nao encontrado!")

