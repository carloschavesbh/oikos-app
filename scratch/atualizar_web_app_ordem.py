# -*- coding: utf-8 -*-
with open("web_app.py", "r", encoding="utf-8") as f:
    text = f.read()

# 1. Assinatura da rota pagina_lancamentos
target_assinatura = '''@app.get("/lancamentos", response_class=HTMLResponse)
async def pagina_lancamentos(
    request: Request,
    mes: Optional[int] = Query(None),
    ano: Optional[int] = Query(None),
    periodo: Optional[str] = Query(None),
    filtro: Optional[str] = Query(None)
):'''

replacement_assinatura = '''@app.get("/lancamentos", response_class=HTMLResponse)
async def pagina_lancamentos(
    request: Request,
    mes: Optional[int] = Query(None),
    ano: Optional[int] = Query(None),
    periodo: Optional[str] = Query(None),
    filtro: Optional[str] = Query(None),
    ordem: Optional[str] = Query(None)
):'''

assert target_assinatura in text, "target_assinatura não encontrado"
text = text.replace(target_assinatura, replacement_assinatura)

# 2. Definição da ordem
target_ordem_pos = "    eh_mes_atual = (ano == hoje.year and mes == hoje.month)\n"
replacement_ordem_pos = """    eh_mes_atual = (ano == hoje.year and mes == hoje.month)

    # Regra: Na ausência de preferência, use data crescente.
    ordem_req = (ordem or "").strip().lower()
    eh_decrescente = (ordem_req in ("decrescente", "desc"))
    ordem_atual = "decrescente" if eh_decrescente else "crescente"
"""
assert target_ordem_pos in text, "target_ordem_pos não encontrado"
text = text.replace(target_ordem_pos, replacement_ordem_pos)

# 3. Ordenação com data completa e desempate estável
target_sort = """    # Mesclar lista de apresentação e ordenar por data decrescente
    transacoes = itens_individuais + lista_grupos
    transacoes.sort(key=lambda x: (x["data"], x.get("id", 0)), reverse=True)"""

replacement_sort = """    # Mesclar lista de apresentação e ordenar por data completa com critério de desempate estável
    transacoes = itens_individuais + lista_grupos
    def obter_chave_ordem(item):
        # Data completa no formato ISO YYYY-MM-DD (nunca dd/mm)
        dt_iso = str(item.get("data") or "")[:10]
        # Desempate determinístico: grupos primeiro, depois por ID e descrição
        eh_grupo = 0 if item.get("is_grupo") else 1
        item_id = int(item.get("id") or 0)
        desc = str(item.get("descricao") or "")
        return (dt_iso, eh_grupo, item_id, desc)

    transacoes.sort(key=obter_chave_ordem, reverse=eh_decrescente)"""

assert target_sort in text, "target_sort não encontrado"
text = text.replace(target_sort, replacement_sort)

# 4. Contexto com ordem_atual
target_ctx = '            "active_tab": "lancamentos"\n        }'
replacement_ctx = '            "ordem_atual": ordem_atual,\n            "active_tab": "lancamentos"\n        }'
assert target_ctx in text, "target_ctx não encontrado"
text = text.replace(target_ctx, replacement_ctx)

with open("web_app.py", "w", encoding="utf-8") as f:
    f.write(text)

print("web_app.py atualizado com sucesso!")

