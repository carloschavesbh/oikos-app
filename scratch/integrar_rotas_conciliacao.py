# -*- coding: utf-8 -*-
import os

with open('web_app.py', 'r', encoding='utf-8') as f:
    conteudo = f.read()

# 1. Atualizar imports se ainda não tiver conciliacao_service
import_antigo = "from fastapi import FastAPI, Request, HTTPException, Form, Query\nfrom fastapi.responses import HTMLResponse, JSONResponse, FileResponse, RedirectResponse\nfrom fastapi.staticfiles import StaticFiles\nfrom fastapi.templating import Jinja2Templates\n\nimport saldo_service\nimport planejamento_service"
import_novo = "from fastapi import FastAPI, Request, HTTPException, Form, Query, UploadFile, File, Body\nfrom fastapi.responses import HTMLResponse, JSONResponse, FileResponse, RedirectResponse\nfrom fastapi.staticfiles import StaticFiles\nfrom fastapi.templating import Jinja2Templates\n\nimport saldo_service\nimport planejamento_service\nimport conciliacao_service"

if import_antigo in conteudo:
    conteudo = conteudo.replace(import_antigo, import_novo)
    print("Imports atualizados com sucesso (LF).")
else:
    import_antigo_crlf = import_antigo.replace("\n", "\r\n")
    import_novo_crlf = import_novo.replace("\n", "\r\n")
    if import_antigo_crlf in conteudo:
        conteudo = conteudo.replace(import_antigo_crlf, import_novo_crlf)
        print("Imports atualizados com sucesso (CRLF).")
    else:
        print("Import antigo não encontrado exatamente!")

# 2. Adicionar rotas ao final de web_app.py se ainda não existirem
rotas_conciliacao = """

# ==========================================
# ROTAS DE CONCILIAÇÃO BANCÁRIA & EXTRATOS
# ==========================================

@app.get("/conciliacao", response_class=HTMLResponse)
async def rota_conciliacao(request: Request):
    \"\"\"Página de conciliação bancária, importação assistida e visão anual de cobertura.\"\"\"
    return templates.TemplateResponse(
        request=request,
        name="conciliacao.html",
        context={"request": request, "active_tab": "conciliacao"}
    )


@app.post("/api/conciliacao/upload")
async def api_conciliacao_upload(
    arquivo: UploadFile = File(...),
    conta: str = Form("Mercado Pago")
):
    \"\"\"Recebe o arquivo CSV do extrato bancário e gera a prévia assistida com matching inteligente sem gravar no banco definitivo.\"\"\"
    conn = conectar_db()
    try:
        conteudo_bytes = await arquivo.read()
        previa = conciliacao_service.processar_previa_importacao(
            conteudo_bytes, arquivo.filename, conta, conn
        )
        return previa
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


@app.post("/api/conciliacao/salvar_rascunho")
async def api_conciliacao_salvar_rascunho(previa: Dict[str, Any] = Body(...)):
    \"\"\"Salva a prévia como um lote pendente em lotes_importacao e lote_itens_conciliacao sem alterar transações.\"\"\"
    conn = conectar_db()
    try:
        lote_id = conciliacao_service.registrar_lote_pendente(previa, conn)
        return {"sucesso": True, "lote_id": lote_id, "status": "pendente"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


@app.post("/api/conciliacao/confirmar")
async def api_conciliacao_confirmar(payload: Dict[str, Any] = Body(...)):
    \"\"\"Aplica o lote de conciliação de forma atômica no banco de dados.\"\"\"
    lote_id = payload.get("lote_id")
    decisoes = payload.get("decisoes", [])
    if not lote_id:
        raise HTTPException(status_code=400, detail="lote_id obrigatório.")

    conn = conectar_db()
    try:
        resumo = conciliacao_service.aplicar_lote_conciliacao(lote_id, decisoes, conn)
        return {"sucesso": True, "lote_id": lote_id, "resumo": resumo}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


@app.post("/api/conciliacao/reverter")
async def api_conciliacao_reverter(payload: Dict[str, Any] = Body(...)):
    \"\"\"Reverte um lote importado, removendo transações geradas e desfazendo vínculos com segurança.\"\"\"
    lote_id = payload.get("lote_id")
    if not lote_id:
        raise HTTPException(status_code=400, detail="lote_id obrigatório.")

    conn = conectar_db()
    try:
        resultado = conciliacao_service.reverter_lote_conciliacao(lote_id, conn)
        return {"sucesso": True, **resultado}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


@app.get("/api/conciliacao/lotes")
async def api_conciliacao_listar_lotes():
    \"\"\"Retorna o histórico de todos os lotes de importação.\"\"\"
    conn = conectar_db()
    try:
        conciliacao_service.inicializar_tabelas_conciliacao(conn)
        cur = conn.cursor()
        cur.execute(\"\"\"
            SELECT id, arquivo_nome, hash_arquivo, banco_ou_conta, periodo_inicio, periodo_fim,
                   total_linhas, total_creditos, total_debitos, saldo_inicial, saldo_final,
                   status, data_importacao
            FROM lotes_importacao
            ORDER BY id DESC
        \"\"\")
        cols = [d[0] for d in cur.description]
        lotes = [dict(zip(cols, r)) for r in cur.fetchall()]
        return {"sucesso": True, "lotes": lotes}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


@app.get("/api/conciliacao/visao_anual")
async def api_conciliacao_visao_anual(ano: Optional[int] = Query(2026)):
    \"\"\"Retorna os dados da Visão Anual e Cobertura de Extratos (Etapa 5).\"\"\"
    conn = conectar_db()
    try:
        conciliacao_service.inicializar_tabelas_conciliacao(conn)
        dados = conciliacao_service.obter_visao_anual_cobertura(ano or 2026, conn)
        return dados
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()
"""

if "/conciliacao" not in conteudo:
    # Se o arquivo tem CRLF, normalizar rotas para CRLF
    if "\r\n" in conteudo:
        rotas_conciliacao = rotas_conciliacao.replace("\n", "\r\n")
    conteudo += rotas_conciliacao
    print("Rotas de conciliação anexadas ao final de web_app.py.")
else:
    print("Rotas de conciliação já existem em web_app.py.")

with open('web_app.py', 'w', encoding='utf-8') as f:
    f.write(conteudo)

print("web_app.py salvo com sucesso!")

