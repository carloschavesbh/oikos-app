import sys

def main():
    path = "web_app.py"
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Top logging and client helper
    old_top = """from google import genai
from google.genai import types

_gemini_api_key_env = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
client = None
if _gemini_api_key_env:
    try:
        client = genai.Client(api_key=_gemini_api_key_env)
    except Exception as _e_init:
        logger.warning(f"[Gemini] Não foi possível inicializar client global: {_e_init}")"""

    new_top = """import logging
logger = logging.getLogger("oikos")

from google import genai
from google.genai import types

_gemini_api_key_env = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
client = None
if _gemini_api_key_env:
    try:
        client = genai.Client(api_key=_gemini_api_key_env)
    except Exception as _e_init:
        logger.warning(f"[Gemini] Não foi possível inicializar client global: {_e_init}")

def obter_gemini_client():
    global client
    _key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if not _key:
        return None
    if client is None:
        try:
            client = genai.Client(api_key=_key)
        except Exception as _e:
            logger.warning(f"[Gemini Client] Erro ao instanciar client sob demanda: {_e}")
            return None
    return client"""

    if old_top not in content:
        print("[ERRO] old_top não encontrado em web_app.py")
        sys.exit(1)

    content = content.replace(old_top, new_top, 1)

    # 2. Atualizar executar_acao_ia para aceitar data e status_pagamento
    old_exec = """        cur.execute(\"\"\"
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, conta, conta_id, pago, afeta_saldo_bancario)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1, 1)
        \"\"\", (hoje, descricao, valor, tipo, categoria_oficial, conta_oficial, conta_id))"""

    new_exec = """        data_trans = str(action.get("data", hoje)).strip() or hoje
        cur.execute(\"\"\"
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, conta, conta_id, pago, status_pagamento, afeta_saldo_bancario)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1, 'pago', 1)
        \"\"\", (data_trans, descricao, valor, tipo, categoria_oficial, conta_oficial, conta_id))"""

    if old_exec not in content:
        print("[ERRO] old_exec não encontrado em web_app.py")
        sys.exit(1)

    content = content.replace(old_exec, new_exec, 1)

    # 3. Atualizar processar_fallback_nlp
    target_nlp_start = 'def processar_fallback_nlp(mensagem: str, conn: sqlite3.Connection) -> Tuple[Optional[Dict[str, Any]], str]:'
    target_nlp_end = '# IA - INTERPRETAÇÃO DE TRANSAÇÕES EM LINGUAGEM NATURAL (/api/ia/interpretar-transacao)'

    idx_start = content.find(target_nlp_start)
    idx_end = content.find(target_nlp_end)
    if idx_start == -1 or idx_end == -1:
        print("[ERRO] Bloco processar_fallback_nlp não delimitado corretamente")
        sys.exit(1)

    new_nlp_block = """def processar_fallback_nlp(mensagem: str, conn: sqlite3.Connection) -> Tuple[Optional[Dict[str, Any]], str]:
    \"\"\"
    Parser NLP local resiliente para o Assistente Oikos:
    - Reconhece registro de turnos da 99
    - Informa saldos e consolidados
    - Reconhece e lança gastos/receitas em linguagem natural via interpretação semântica
    \"\"\"
    txt = mensagem.lower().strip()
    hoje = date.today().isoformat()

    # 1. Turno de motorista: ex "Turno de hoje 150 online e 40 dinheiro", "turno 150 on e 40 din"
    m_turno = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:on|online).*?(\d+(?:[.,]\d+)?)\s*(?:din|dinheiro|físico|fisico|pix)", txt)
    if not m_turno:
        m_turno = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:din|dinheiro|físico|fisico|pix).*?(\d+(?:[.,]\d+)?)\s*(?:on|online)", txt)
        if m_turno:
            din_val = float(m_turno.group(1).replace(",", "."))
            onl_val = float(m_turno.group(2).replace(",", "."))
            action = {"acao": "turno", "data": hoje, "online": onl_val, "dinheiro": din_val, "horas": 0.0, "km": 0.0, "obs": ""}
            ok, msg = executar_acao_ia(conn, action)
            return action, msg

    if m_turno:
        onl_val = float(m_turno.group(1).replace(",", "."))
        din_val = float(m_turno.group(2).replace(",", "."))
        action = {"acao": "turno", "data": hoje, "online": onl_val, "dinheiro": din_val, "horas": 0.0, "km": 0.0, "obs": ""}
        ok, msg = executar_acao_ia(conn, action)
        return action, msg

    # 2. Consulta de Saldo: ex "qual meu saldo", "quanto tenho no MP", "saldos", "extrato"
    if any(k in txt for k in ["saldo", "quanto tenho", "extrato", "caixa", "meus saldos"]):
        res_saldo = saldo_service.calcular_saldo_consolidado(conn)
        saldo_livre = float(res_saldo.get("saldo_consolidado", 0.0))
        contas_lista = res_saldo.get("contas", [])
        partes = [f"{c['conta_nome']}: {formatar_moeda_br(float(c['saldo_atual']))}" for c in contas_lista if c.get("tipo") != "cofrinho"]
        txt_saldos = " | ".join(partes)
        return None, f"💰 Saldos Atuais: {txt_saldos} (Consolidado Livre: {formatar_moeda_br(saldo_livre)})."

    # 3. Lançamento de Gastos e Receitas em Linguagem Natural
    res_ia = interpretar_frase_transacao_com_fallback(mensagem, conn)
    if res_ia and res_ia.get("sucesso") and res_ia.get("dados"):
        d = res_ia["dados"]
        valor = float(d.get("valor", 0.0))
        if valor > 0 and d.get("descricao"):
            palavras_transacao = [
                "gastei", "paguei", "comprei", "abasteci", "coloquei", "recebi", "ganhei",
                "lançar", "lancar", "registrar", "adicionar", "gasto", "despesa", "receita",
                "gasolina", "combustivel", "combustível", "etanol", "mercado", "supermercado",
                "almoço", "almoco", "lanche", "restaurante", "farmacia", "farmácia", "remedio",
                "remédio", "luz", "agua", "água", "internet", "corrida", "uber", "99"
            ]
            if any(k in txt for k in palavras_transacao) or "r$" in txt:
                action = {
                    "acao": "transacao",
                    "tipo": d.get("tipo", "despesa"),
                    "valor": valor,
                    "descricao": d.get("descricao", "Lançamento"),
                    "categoria": d.get("categoria_sugerida", "Outros"),
                    "conta": d.get("conta_sugerida", "Mercado Pago"),
                    "data": d.get("data", hoje)
                }
                ok, msg = executar_acao_ia(conn, action)
                return action, msg

    return None, "Olá, Carlos! Sou o Assistente Oikos. Posso registrar seus gastos (ex: 'gastei 50 no mercado' ou 'paguei 89 de luz no MP'), turnos da 99 ('turno de hoje 150 online e 40 dinheiro') ou informar saldos atuais ('qual meu saldo')."

"""

    content = content[:idx_start] + new_nlp_block + "\n\n# =============================================================================\n" + content[idx_end:]

    # 4. Atualizar @app.post("/api/chat")
    target_chat_start = '@app.post("/api/chat")'
    target_chat_end = '# ROTAS DO MÓDULO DE PATRIMÔNIO & BENS'
    idx_chat_start = content.find(target_chat_start)
    idx_chat_end = content.find(target_chat_end)
    if idx_chat_start == -1 or idx_chat_end == -1:
        print("[ERRO] Bloco /api/chat não delimitado corretamente")
        sys.exit(1)

    new_chat_block = """@app.post("/api/chat")
async def api_chat(request: Request):
    \"\"\"
    Endpoint de Chat Inteligente integrado com Gemini API nativo e financas_casa.db.
    Recebe { "mensagem": str }.
    Trata erros sem retornar 500, oferecendo feedback claro e processamento resiliente.
    \"\"\"
    conn = conectar_db()
    try:
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            body = await request.json()
            mensagem = str(body.get("mensagem", "")).strip()
        else:
            form = await request.form()
            mensagem = str(form.get("mensagem", "")).strip()

        if not mensagem:
            return JSONResponse({"sucesso": False, "resposta": "Por favor, digite uma mensagem."})

        # Contexto dinâmico das finanças e turnos em tempo real
        ctx = obter_contexto_oikos_para_gemini(conn)

        system_instruction = f\"\"\"Você é o Assistente Inteligente do Oikos, o ecossistema familiar de finanças e central de motorista de aplicativo.
Seu tom é profissional, extremamente direto, curto e objetivo (sem introduções prolixas, enrolação ou floreados).

Hoje é {ctx['hoje']} ({ctx['dia_semana']}).

--- DADOS ATUAIS DE FINANCAS_CASA.DB ---
Saldos das Contas:
{ctx['saldos']}
Saldo Livre Consolidado: R$ {ctx['saldo_livre']:.2f}

Últimos Lançamentos Registrados:
{ctx['ultimas_trans']}

Status do Turno de Hoje (Oikos Drive):
{ctx['turno_hoje']}

--- INSTRUÇÕES DE AÇÃO ---
1. Se a mensagem for sobre LANÇAR UM GASTO ou RECEITA (ex: "gastei 50 no mercado no cartão", "recebi 120 da corrida", "gastei 50 de gasolina no MP", "paguei 89 de luz hoje"):
   Você DEVE incluir OBRIGATORIAMENTE na PRIMEIRA LINHA da resposta um comando no formato:
   ACTION: {{\"acao\": \"transacao\", \"tipo\": \"despesa\"|\"receita\", \"valor\": float, \"descricao\": \"<descrição curta>\", \"categoria\": \"<categoria>\", \"conta\": \"Mercado Pago\"|\"Dinheiro / Carteira\"|\"99Pay\"}}
   Seguido imediatamente na próxima linha por uma confirmação curta e direta do registro.

2. Se a mensagem for sobre REGISTRAR ou ATUALIZAR TURNO do Oikos Drive (ex: "turno de hoje 150 online e 40 dinheiro"):
   Você DEVE incluir OBRIGATORIAMENTE na PRIMEIRA LINHA da resposta um comando no formato:
   ACTION: {{\"acao\": \"turno\", \"data\": \"{ctx['hoje']}\", \"online\": float, \"dinheiro\": float, \"horas\": float, \"km\": float, \"obs\": \"\"}}
   Seguido imediatamente na próxima linha por uma confirmação curta e direta.

3. Se a mensagem for uma DÚVIDA ou PERGUNTA (ex: "quanto tenho no Mercado Pago?", "qual meu saldo?"):
   Responda de forma direta e curta em 1 linha com os números exatos dos saldos acima, sem linha ACTION.
\"\"\"

        api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        client_gemini = obter_gemini_client() if api_key else None
        
        modelos = ["gemini-2.5-flash", "gemini-3.8-flash"]
        resposta_texto = None

        if client_gemini and hasattr(client_gemini, "aio"):
            for mod in modelos:
                try:
                    resp = await asyncio.wait_for(
                        client_gemini.aio.models.generate_content(
                            model=mod,
                            contents=mensagem,
                            config=types.GenerateContentConfig(
                                system_instruction=system_instruction,
                                temperature=0.2
                            )
                        ),
                        timeout=5.0
                    )
                    if resp and resp.text:
                        resposta_texto = resp.text.strip()
                        break
                except Exception as ex_gemini:
                    logger.warning(f"[Chat IA] Modelo {mod} indisponível ou falhou: {ex_gemini}")
                    continue

        acao_executada = None
        if resposta_texto:
            m_act = re.search(r"ACTION:\s*(\{.*?\})", resposta_texto, re.DOTALL)
            if m_act:
                try:
                    act_json = json.loads(m_act.group(1))
                    ok_act, msg_act = executar_acao_ia(conn, act_json)
                    acao_executada = act_json
                    resposta_limpa = re.sub(r"ACTION:\s*\{.*?\}\s*", "", resposta_texto, flags=re.DOTALL).strip()
                    if not resposta_limpa:
                        resposta_limpa = msg_act
                    resposta_texto = resposta_limpa
                except Exception as ex_act:
                    logger.warning(f"[Chat IA] Falha ao processar ACTION da IA: {ex_act}")
        else:
            # Fallback local semântico e contextual
            acao_executada, resposta_texto = processar_fallback_nlp(mensagem, conn)

        return JSONResponse({
            "sucesso": True,
            "resposta": resposta_texto or "Comando processado com sucesso.",
            "acao": acao_executada,
            "modo": "gemini" if (client_gemini and resposta_texto and not acao_executada) else "local",
            "chave_configurada": bool(api_key)
        })
    except Exception as e:
        conn.rollback()
        logger.error(f"[Chat IA] Erro capturado em api_chat: {e}")
        try:
            acao_fb, fallback_resp = processar_fallback_nlp(mensagem, conn)
            return JSONResponse({
                "sucesso": True,
                "resposta": fallback_resp,
                "acao": acao_fb,
                "modo": "fallback",
                "chave_configurada": False
            })
        except Exception:
            return JSONResponse(status_code=200, content={
                "sucesso": False,
                "resposta": "Desculpe, ocorreu uma instabilidade momentânea ao processar sua mensagem. Tente novamente.",
                "erro": str(e),
                "modo": "erro"
            })
    finally:
        conn.close()

# ============================================================================
"""

    content = content[:idx_chat_start] + new_chat_block + content[idx_chat_end:]

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

    print("[OK] web_app.py atualizado com sucesso!")

if __name__ == "__main__":
    main()

