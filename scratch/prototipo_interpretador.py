# -*- coding: utf-8 -*-
"""
Testa a lógica de interpretação de linguagem natural para transações (Gemini + fallback semântico resiliente)
"""
import os
import re
import json
import datetime

def interpretar_transacao_texto(texto: str, hoje_date=None, categorias=None, contas=None):
    if hoje_date is None:
        hoje_date = datetime.date.today()
    
    hoje_iso = hoje_date.isoformat()
    ontem_iso = (hoje_date - datetime.timedelta(days=1)).isoformat()
    anteontem_iso = (hoje_date - datetime.timedelta(days=2)).isoformat()

    api_key = os.environ.get("GEMINI_API_KEY")
    
    # 1. Se GEMINI_API_KEY estiver configurada, tenta via google.genai
    if api_key:
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(api_key=api_key)
            cats_str = ", ".join(categorias or ["Alimentação", "Moradia/Contas", "HABITAÇÃO", "Transporte", "Combustível", "Saúde", "Pessoal", "Salário", "99 / Chaves (Carlos)"])
            contas_str = ", ".join(contas or ["Mercado Pago", "Dinheiro / Carteira", "99Pay"])

            sys_prompt = f"""Você é um assistente financeiro especialista em extrair dados de transações a partir de texto em linguagem natural.
Data de referência de HOJE: {hoje_iso}.
Data de ONTEM: {ontem_iso}.
Data de ANTEONTEM: {anteontem_iso}.

Categorias válidas disponíveis: [{cats_str}].
Contas disponíveis: [{contas_str}].

Extraia estritamente um JSON com:
{{
  "tipo": "despesa" ou "receita",
  "descricao": string com o motivo/local curto (ex: "Luz", "Almoço", "Corrida 99"),
  "valor": float positivo,
  "data": "YYYY-MM-DD",
  "categoria_sugerida": string (a mais próxima da lista de categorias válidas),
  "conta_sugerida": string (a mais próxima da lista de contas disponíveis)
}}
"""
            resp = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=texto,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1,
                    system_instruction=sys_prompt
                )
            )
            if resp and resp.text:
                dados = json.loads(resp.text)
                return {"sucesso": True, "motor": "gemini", "dados": dados}
        except Exception as e:
            print(f"[Aviso] Falha na chamada da Gemini API: {e}. Acionando fallback semântico local.")

    # 2. Fallback Semântico Local Determinístico (Alta Resiliência e Offline-first)
    t_lower = texto.lower().strip()
    
    # Identificar Tipo
    palavras_receita = ["recebi", "ganhei", "entrou", "salario", "salário", "pix recebido", "deposito", "depósito", "corrida", "venda", "recebimento"]
    eh_receita = any(w in t_lower for w in palavras_receita) and not any(w in t_lower for w in ["paguei", "gastei", "comprei"])
    tipo = "receita" if eh_receita else "despesa"

    # Identificar Valor
    # Procura R$ 123,45 ou 123.45 ou número isolado
    m_val = re.search(r'(?:r\$\s*)?(\d+(?:[.,]\d{1,2})?)', t_lower)
    valor = 0.0
    if m_val:
        v_str = m_val.group(1).replace(',', '.')
        try:
            valor = float(v_str)
        except ValueError:
            valor = 0.0

    if valor <= 0:
        return {"sucesso": False, "erro": "Não foi possível identificar o valor da transação no texto."}

    # Identificar Data
    data_res = hoje_iso
    if "anteontem" in t_lower:
        data_res = anteontem_iso
    elif "ontem" in t_lower:
        data_res = ontem_iso
    elif "hoje" in t_lower:
        data_res = hoje_iso
    else:
        # Verifica se tem padrão dia XX ou DD/MM
        m_dia = re.search(r'(?:dia\s*)?(\d{1,2})(?:/(\d{1,2}))?', t_lower)
        if m_dia and m_dia.group(1) and not (m_val and m_dia.group(1) == m_val.group(1)):
            dia = int(m_dia.group(1))
            mes = int(m_dia.group(2)) if m_dia.group(2) else hoje_date.month
            ano = hoje_date.year
            try:
                data_res = datetime.date(ano, mes, dia).isoformat()
            except Exception:
                data_res = hoje_iso

    # Identificar Conta
    conta_sug = "Mercado Pago"
    if any(k in t_lower for k in ["dinheiro", "carteira", "em espécie", "especie", "bolso", "saque"]):
        conta_sug = "Dinheiro / Carteira"
    elif any(k in t_lower for k in ["99pay", "99 pay", "saldo 99", "app 99"]):
        conta_sug = "99Pay"
    elif any(k in t_lower for k in ["mercado pago", "mercadopago", "mp", "pix"]):
        conta_sug = "Mercado Pago"
    elif any(k in t_lower for k in ["inter", "cartao inter", "cartão inter"]):
        conta_sug = "Cartão Inter Aparecida"

    # Identificar Categoria e Descrição
    cat_sug = "Outros"
    desc_sug = "Despesa Diversa" if tipo == "despesa" else "Receita Diversa"

    if any(k in t_lower for k in ["luz", "energia", "enel", "cemig", "cpfl"]):
        cat_sug = "Moradia/Contas"
        desc_sug = "Conta de Luz / Energia"
    elif any(k in t_lower for k in ["agua", "água", "sabesp", "copasa", "sanepar"]):
        cat_sug = "Moradia/Contas"
        desc_sug = "Conta de Água"
    elif any(k in t_lower for k in ["internet", "claro", "vivo", "tim", "fibra", "banda larga"]):
        cat_sug = "Moradia/Contas"
        desc_sug = "Internet / Telefonia"
    elif any(k in t_lower for k in ["gasolina", "combustivel", "combustível", "etanol", "diesel", "posto", "abastecer", "abastecimento"]):
        cat_sug = "Combustível (Trabalho)"
        desc_sug = "Combustível"
    elif any(k in t_lower for k in ["almoço", "almoco", "jantar", "refeição", "refeicao", "lanche", "mcdonalds", "burger", "restaurante", "pizza"]):
        cat_sug = "Alimentação"
        desc_sug = "Almoço / Refeição" if "almoço" in t_lower or "almoco" in t_lower else "Alimentação"
    elif any(k in t_lower for k in ["mercado", "supermercado", "compras", "feira", "açougue", "acougue", "padaria"]):
        cat_sug = "Supermercado"
        desc_sug = "Supermercado"
    elif any(k in t_lower for k in ["corrida", "99", "uber", "passageiro", "viagem"]):
        if tipo == "receita":
            cat_sug = "99 / Chaves (Carlos)"
            desc_sug = "Corrida 99"
        else:
            cat_sug = "Transporte"
            desc_sug = "Corrida de Aplicativo"
    elif any(k in t_lower for k in ["farmacia", "farmácia", "remedio", "remédio", "droga", "medicamento"]):
        cat_sug = "Saúde"
        desc_sug = "Farmácia / Medicamentos"
    elif any(k in t_lower for k in ["salario", "salário", "adiantamento", "pagamento salário"]):
        cat_sug = "Salário"
        desc_sug = "Salário"
    else:
        # Remove palavras de ação para pegar o que sobrou como descrição
        limpo = re.sub(r'(paguei|gastei|comprei|recebi|ganhei|ontem|hoje|anteontem|no\s+mercado\s+pago|no\s+dinheiro|na\s+99pay|r\$|\d+(?:[.,]\d+)?|de\s+)', '', t_lower)
        limpo = limpo.strip().capitalize()
        if limpo:
            desc_sug = limpo
        cat_sug = "Alimentação" if "almoço" in desc_sug.lower() else "Moradia/Contas"

    return {
        "sucesso": True,
        "motor": "fallback_local",
        "dados": {
            "tipo": tipo,
            "descricao": desc_sug,
            "valor": valor,
            "data": data_res,
            "categoria_sugerida": cat_sug,
            "conta_sugerida": conta_sug
        }
    }

# Teste local dos dois exemplos solicitados
res_a = interpretar_transacao_texto("Paguei 89 de luz hoje no Mercado Pago")
print("Teste A:", json.dumps(res_a, indent=2, ensure_ascii=False))

res_b = interpretar_transacao_texto("Recebi 150 de corrida 99 ontem")
print("Teste B:", json.dumps(res_b, indent=2, ensure_ascii=False))

