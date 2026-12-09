#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Web App FastAPI + PWA - Gerenciador Financeiro & Central Operacional
Interface limpa, moderna, responsiva (Tailwind CSS) e otimizada para Desktop e Mobile (Xiaomi 12).
Preserva app.py intacto como backup.
"""

import os
import re
import json
import sqlite3
import calendar
import asyncio
import datetime
from datetime import date, timedelta
from typing import Optional, Dict, Any, List, Tuple
from decimal import Decimal

from fastapi import FastAPI, Request, HTTPException, Form, Query, UploadFile, File, Body
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

import saldo_service
import planejamento_service
import conciliacao_service

import logging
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
    return client

import patrimonio_service
import objetivos_service
import planejamento_anual_service
import database

def obter_caminho_banco() -> str:
    """Resolve o caminho do banco de dados SQLite com seguranca e robustez.
    1. Se OIKOS_DB_PATH estiver definido no ambiente (como no Render Disk), respeita prioritariamente.
    2. Caso contrario, procura financas_remodelacao.db (se existir localmente no ambiente de desenvolvimento).
    3. Se nao existir, utiliza o banco estavel financas_casa.db presente no repositorio.
    4. Garante que nunca cria um banco vazio no vazio sem aviso.
    """
    env_path = os.environ.get("OIKOS_DB_PATH")
    if env_path:
        return os.path.abspath(env_path)

    base_dir = os.path.dirname(os.path.abspath(__file__))
    caminho_remodelacao = os.path.join(base_dir, "financas_remodelacao.db")
    caminho_casa = os.path.join(base_dir, "financas_casa.db")

    if os.path.exists(caminho_remodelacao):
        return caminho_remodelacao
    if os.path.exists(caminho_casa):
        return caminho_casa

    return caminho_casa

DB_PATH = obter_caminho_banco()

app = FastAPI(
    title="Oikos - Gestão Financeira Familiar",
    description="Oikos • Mordomia & Gestão Familiar",
    version="2.0.0"
)


@app.middleware("http")
async def adicionar_server_timing(request: Request, call_next):
    import time as _t
    t0 = _t.perf_counter()
    response = await call_next(request)
    dur_ms = round((_t.perf_counter() - t0) * 1000.0, 1)
    response.headers["Server-Timing"] = f"app;dur={dur_ms}"
    if dur_ms > 500 and not request.url.path.startswith("/static"):
        print(f"[Server-Timing] {request.method} {request.url.path} -> {dur_ms}ms", flush=True)
    return response


_AUTH_ROTAS_PUBLICAS = ("/healthz", "/login", "/logout", "/manifest.json", "/sw.js", "/favicon.ico", "/api/webhooks/mercadopago")


def _verificar_senha_oikos(senha_digitada: str) -> bool:
    import hashlib, hmac
    hash_env = os.getenv("OIKOS_PASSWORD_HASH", "").strip()
    pass_env = os.getenv("OIKOS_PASSWORD", "").strip()
    if hash_env:
        # Formato esperado: pbkdf2_sha256$<salt>$<hex> ou sha256$<hex> ou hex puro
        if hash_env.startswith("pbkdf2_sha256$"):
            partes = hash_env.split("$")
            if len(partes) == 3:
                dk = hashlib.pbkdf2_hmac("sha256", senha_digitada.encode("utf-8"), partes[1].encode("utf-8"), 100_000).hex()
                return hmac.compare_digest(dk, partes[2])
        calc = hashlib.sha256(senha_digitada.encode("utf-8")).hexdigest()
        return hmac.compare_digest(calc, hash_env)
    if pass_env:
        h_env = hashlib.sha256(pass_env.encode("utf-8")).hexdigest()
        h_dig = hashlib.sha256(senha_digitada.encode("utf-8")).hexdigest()
        return hmac.compare_digest(h_dig, h_env)
    return False


def _assinar_sessao(usuario: str) -> str:
    import hmac, hashlib
    secret = (os.getenv("OIKOS_SESSION_SECRET") or os.getenv("OIKOS_PASSWORD_HASH") or os.getenv("OIKOS_PASSWORD") or "oikos-dev-secret").encode("utf-8")
    sig = hmac.new(secret, usuario.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{usuario}:{sig}"


def _validar_cookie_sessao(cookie_val: Optional[str]) -> bool:
    import hmac
    if not cookie_val or ":" not in cookie_val:
        return False
    usuario, _ = cookie_val.split(":", 1)
    esperado = _assinar_sessao(usuario)
    return hmac.compare_digest(cookie_val, esperado)


@app.middleware("http")
async def exigir_autenticacao_oikos(request: Request, call_next):
    user_env = os.getenv("OIKOS_USER", "").strip()
    tem_credencial = bool(user_env and (os.getenv("OIKOS_PASSWORD_HASH") or os.getenv("OIKOS_PASSWORD")))
    if not tem_credencial:
        return await call_next(request)

    path = request.url.path
    if path in _AUTH_ROTAS_PUBLICAS or path.startswith("/static/") or path.startswith("/imagem/"):
        return await call_next(request)

    cookie_val = request.cookies.get("oikos_session")
    if _validar_cookie_sessao(cookie_val):
        return await call_next(request)

    if path.startswith("/api/") or "application/json" in request.headers.get("accept", ""):
        return JSONResponse(status_code=401, content={"sucesso": False, "erro": "Não autenticado."})
    return RedirectResponse(url="/login", status_code=302)


@app.get("/healthz", include_in_schema=False)
def healthz():
    """Healthcheck leve para Docker/Coolify sem consultar o banco."""
    return {"status": "ok"}


@app.get("/login", response_class=HTMLResponse, include_in_schema=False)
def pagina_login(request: Request, erro: Optional[str] = None):
    msg_erro = '<p class="text-xs text-rose-400 font-semibold text-center">Usuário ou senha inválidos.</p>' if erro else ""
    return HTMLResponse(f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Login • Oikos</title><script src="https://cdn.tailwindcss.com"></script></head>
<body class="bg-[#0e0e0e] text-white min-h-screen flex items-center justify-center p-4">
  <form method="post" action="/login" class="bg-[#171717] border border-[#262626] p-6 rounded-2xl w-full max-w-sm space-y-4 shadow-2xl">
    <div class="text-center"><h1 class="text-xl font-black tracking-tight">OIKOS</h1><p class="text-xs text-slate-400">Acesso Restrito</p></div>
    {msg_erro}
    <div><label class="block text-xs font-bold text-slate-300 mb-1">Usuário</label>
    <input type="text" name="username" required autofocus class="w-full px-3 py-2 rounded-xl bg-[#212121] border border-[#2e2e2e] text-sm text-white"></div>
    <div><label class="block text-xs font-bold text-slate-300 mb-1">Senha</label>
    <input type="password" name="password" required class="w-full px-3 py-2 rounded-xl bg-[#212121] border border-[#2e2e2e] text-sm text-white"></div>
    <button type="submit" class="w-full py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 font-bold text-sm text-white cursor-pointer">Entrar</button>
  </form>
</body></html>""")


@app.post("/login", include_in_schema=False)
async def fazer_login(username: str = Form(...), password: str = Form(...)):
    user_env = os.getenv("OIKOS_USER", "").strip()
    if username.strip() == user_env and _verificar_senha_oikos(password):
        resp = RedirectResponse(url="/", status_code=302)
        eh_prod = os.getenv("APP_ENV", "").strip().lower() == "production"
        resp.set_cookie(
            key="oikos_session",
            value=_assinar_sessao(username.strip()),
            httponly=True,
            secure=eh_prod,
            samesite="lax",
            max_age=60 * 60 * 24 * 30,
        )
        return resp
    return RedirectResponse(url="/login?erro=1", status_code=302)


@app.post("/logout", include_in_schema=False)
def fazer_logout():
    resp = RedirectResponse(url="/login", status_code=302)
    resp.delete_cookie("oikos_session")
    return resp

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Garante que nenhum erro interno derrube o FastAPI ou cause tela branca sem tratamento."""
    import traceback, sys
    print(f"[ERRO GLOBAL 500] Rota: {request.method} {request.url.path}", file=sys.stderr, flush=True)
    print(traceback.format_exc(), file=sys.stderr, flush=True)
    accept = request.headers.get("accept", "")
    if "application/json" in accept or request.url.path.startswith("/api/"):
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": "Erro interno no servidor."})
    return HTMLResponse(
        status_code=500,
        content="""
        <!DOCTYPE html>
        <html lang="pt-BR">
        <head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><title>Oikos • Recuperação</title>
        <script src="https://cdn.tailwindcss.com"></script></head>
        <body class="bg-slate-900 text-white min-h-screen flex items-center justify-center p-4">
          <div class="bg-slate-800 border border-slate-700 p-6 rounded-2xl max-w-md w-full text-center space-y-4 shadow-2xl">
            <span class="text-4xl">🛡️</span>
            <h2 class="text-lg font-bold text-white">Oikos • Recuperação do Sistema</h2>
            <p class="text-xs text-slate-400">Uma falha temporária foi contida com segurança sem comprometer seus dados.</p>
            <a href="/" class="inline-block px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold rounded-xl transition">Voltar ao Início</a>
          </div>
        </body>
        </html>
        """
    )

# Garantir existência de pastas estáticas e templates
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
STATIC_DIR = os.path.join(BASE_DIR, "static")
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
IMAGEM_DIR = os.path.join(BASE_DIR, "Imagem")

os.makedirs(STATIC_DIR, exist_ok=True)
os.makedirs(TEMPLATES_DIR, exist_ok=True)
os.makedirs(IMAGEM_DIR, exist_ok=True)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")
app.mount("/imagem", StaticFiles(directory=IMAGEM_DIR), name="imagem")
templates = Jinja2Templates(directory=TEMPLATES_DIR)
OIKOS_EDICAO_NOME = os.environ.get("OIKOS_EDICAO_NOME", "Pessoal")
templates.env.globals["OIKOS_EDICAO_NOME"] = OIKOS_EDICAO_NOME


async def _loop_sincronizar_mercadopago():
    """Tarefa em segundo plano que sincroniza movimentações e saldo do Mercado Pago a cada 15 minutos."""
    await asyncio.sleep(30)
    while True:
        try:
            from services.mercadopago_service import sincronizar_mercadopago
            data_ini = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
            res = await asyncio.to_thread(sincronizar_mercadopago, data_inicio=data_ini)
            print(
                f"[MP Auto-Sync] status={res.get('status')} importados={res.get('importados', 0)} saldo_mp={res.get('saldo_real_mp')}",
                flush=True,
            )
        except Exception as e:
            print(f"[MP Auto-Sync] Erro na sincronização automática: {e}", flush=True)
        await asyncio.sleep(15 * 60)


@app.on_event("startup")
async def startup_event():
    try:
        conn = conectar_db()
        conn.close()
    except Exception as e:
        print(f"Aviso no startup ao inicializar banco: {e}")
    asyncio.create_task(_loop_sincronizar_mercadopago())


@app.get("/manifest.json", include_in_schema=False)
async def rota_manifest():
    return FileResponse(os.path.join(STATIC_DIR, "manifest.json"), media_type="application/manifest+json")


@app.get("/sw.js", include_in_schema=False)
async def rota_sw():
    return FileResponse(os.path.join(STATIC_DIR, "sw.js"), media_type="application/javascript")


@app.get("/favicon.ico", include_in_schema=False)
async def rota_favicon():
    return FileResponse(os.path.join(STATIC_DIR, "app-icon.png"), media_type="image/png")


_schema_garantido = False

def garantir_esquema_banco(conn: sqlite3.Connection) -> None:
    """Garante de forma idempotente que todas as tabelas e colunas necessarias
    existam no banco conectado, preservando 100% dos dados historicos existentes."""
    cur = conn.cursor()

    # 1. Inicializar tabelas novas dos servicos
    patrimonio_service.inicializar_tabelas_patrimonio(conn)
    objetivos_service.inicializar_tabelas_objetivos(conn)
    conciliacao_service.inicializar_tabelas_conciliacao(conn)
    planejamento_anual_service.inicializar_tabelas_renda_e_anual(conn)

    # 2. Assegurar colunas essenciais na tabela transacoes
    cur.execute("PRAGMA table_info(transacoes)")
    cols_trans = {c[1] for c in cur.fetchall()}
    novas_cols_trans = [
        ("data_liquidacao", "TEXT"),
        ("subcategoria", "TEXT"),
        ("titular", "TEXT DEFAULT 'A Confirmar'"),
        ("afeta_saldo_bancario", "INTEGER DEFAULT 1"),
        ("lote_importacao_id", "INTEGER"),
        ("conciliado_com_extrato", "INTEGER DEFAULT 0"),
        ("ref_externa", "TEXT"),
        ("origem", "TEXT"),
        ("juros", "REAL DEFAULT 0"),
        ("desconto", "REAL DEFAULT 0"),
        ("motivo_ajuste", "TEXT"),
        ("status_pagamento", "TEXT DEFAULT 'pendente'"),
        ("status_conciliacao_fatura", "TEXT DEFAULT 'normal'"),
        ("id_externo", "TEXT"),
    ]
    for col_name, col_type in novas_cols_trans:
        if col_name not in cols_trans:
            try:
                cur.execute(f"ALTER TABLE transacoes ADD COLUMN {col_name} {col_type}")
            except Exception:
                pass

    # 3. Assegurar coluna finalidade na tabela cofrinhos
    cur.execute("PRAGMA table_info(cofrinhos)")
    cols_cof = {c[1] for c in cur.fetchall()}
    if "finalidade" not in cols_cof:
        try:
            cur.execute("ALTER TABLE cofrinhos ADD COLUMN finalidade TEXT DEFAULT 'reserva'")
        except Exception:
            pass

    # 4. Assegurar coluna bem_id na tabela dividas_gerenciamento
    cur.execute("PRAGMA table_info(dividas_gerenciamento)")
    cols_div = {c[1] for c in cur.fetchall()}
    if "bem_id" not in cols_div:
        try:
            cur.execute("ALTER TABLE dividas_gerenciamento ADD COLUMN bem_id INTEGER REFERENCES bens(id)")
        except Exception:
            pass

  

    # 5. Tabelas do Simulador de Decisão
    try:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS simulador_itens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                descricao TEXT NOT NULL,
                valor_estimado REAL NOT NULL,
                tipo TEXT NOT NULL CHECK(tipo IN ('urgencia', 'necessidade', 'desejo')),
                solicitante TEXT NOT NULL DEFAULT 'Carlos',
                selecionado INTEGER NOT NULL DEFAULT 1,
                status TEXT NOT NULL DEFAULT 'rascunho',
                criado_em TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS simulador_config (
                chave TEXT PRIMARY KEY,
                valor TEXT NOT NULL
            )
        """)
        cur.execute("INSERT OR IGNORE INTO simulador_config (chave, valor) VALUES ('teto_orcamento', '1500.00')")
    except Exception as e:
        print(f"Aviso ao inicializar tabelas do simulador: {e}")

    conn.commit()


_ESQUEMA_VERIFICADO = False


def garantir_indices_banco(conn) -> None:
    """Cria índices essenciais para acelerar consultas de dashboard, filtros e contas."""
    cur = conn.cursor()
    indices = [
        "CREATE INDEX IF NOT EXISTS idx_transacoes_data ON transacoes (data)",
        "CREATE INDEX IF NOT EXISTS idx_transacoes_conta ON transacoes (conta)",
        "CREATE INDEX IF NOT EXISTS idx_transacoes_categoria ON transacoes (categoria)",
        "CREATE INDEX IF NOT EXISTS idx_transacoes_pago ON transacoes (pago)",
        "CREATE INDEX IF NOT EXISTS idx_transacoes_id_externo ON transacoes (id_externo)",
    ]
    for sql_idx in indices:
        try:
            cur.execute(sql_idx)
        except Exception as e:
            print(f"Aviso ao criar índice: {e}")
    conn.commit()


@app.on_event("startup")
def inicializar_banco_no_startup():
    """Executa verificação de esquema e índices apenas uma vez na inicialização do servidor."""
    global _ESQUEMA_VERIFICADO
    if _ESQUEMA_VERIFICADO:
        return
    try:
        conn = database.conectar_db_hibrido(pooled=False, db_path_sqlite=DB_PATH)
        garantir_esquema_banco(conn)
        garantir_indices_banco(conn)
        conn.close()
        _ESQUEMA_VERIFICADO = True
        print("Esquema e índices verificados com sucesso no startup.", flush=True)
    except Exception as e:
        print(f"Aviso ao inicializar esquema no startup: {e}", flush=True)


def conectar_db(pooled: bool = True):
    """Abre conexão oficial com suporte transparente a PostgreSQL (Neon) ou SQLite."""
    return database.conectar_db_hibrido(pooled=pooled, db_path_sqlite=DB_PATH)


def formatar_moeda_br(valor: Any) -> str:
    """Formata qualquer valor decimal/numérico no padrão monetário brasileiro R$ 1.234,56 sem duplicar símbolos."""
    if valor is None or valor == "":
        return "R$ 0,00"
    if isinstance(valor, str):
        s_clean = valor.strip()
        if s_clean.startswith("R$"):
            s_num = s_clean.replace("R$", "").strip().replace(".", "").replace(",", ".")
            try:
                val = float(s_num)
            except Exception:
                return re.sub(r'^(?:R\$\s*)+', 'R$ ', s_clean)
        else:
            try:
                val = float(s_clean.replace(".", "").replace(",", ".")) if ("," in s_clean and "." in s_clean) else float(s_clean.replace(",", "."))
            except Exception:
                return f"R$ {valor}"
    else:
        try:
            val = float(valor)
        except Exception:
            return f"R$ {valor}"

    negativo = val < 0
    val = abs(val)
    partes = f"{val:,.2f}".split(".")
    inteira = partes[0].replace(",", ".")
    decimal = partes[1]
    sinal = "-" if negativo else ""
    return f"{sinal}R$ {inteira},{decimal}"


# Registrar filtros no Jinja2
templates.env.filters["moeda"] = formatar_moeda_br


def formatar_horas_br(val) -> str:
    """Formata valor numérico de horas no padrão brasileiro: 4,0 h ou 1,5 h."""
    if val is None or val == "":
        return "0,0 h"
    try:
        f = float(val)
        return f"{f:.1f}".replace(".", ",") + " h"
    except Exception:
        s = str(val).strip()
        if s.endswith("h") or s.endswith(" h"):
            s_num = s.rstrip("h").strip().replace(".", ",")
            return f"{s_num} h"
        return f"{val} h"


def formatar_pct_br(val) -> str:
    """Formata valor percentual no padrão brasileiro: 100,0% ou 3,4%."""
    if val is None or val == "":
        return "0,0%"
    try:
        f = float(val)
        return f"{f:.1f}".replace(".", ",") + "%"
    except Exception:
        return f"{val}%"


templates.env.filters["horas_br"] = formatar_horas_br
templates.env.filters["pct_br"] = formatar_pct_br


def formatar_numero_br(val, casas: int = 1) -> str:
    """Formata valor numérico decimal com vírgula (ex: 1,5 ou 10)."""
    if val is None or val == "":
        return "0"
    try:
        f = float(val)
        if casas == 0 or f == int(f):
            return str(int(f))
        fmt = f"{{:.{casas}f}}"
        return fmt.format(f).replace(".", ",")
    except Exception:
        return str(val)


templates.env.filters["horas_br"] = formatar_horas_br
templates.env.filters["pct_br"] = formatar_pct_br
templates.env.filters["numero_br"] = formatar_numero_br


def obter_icone_categoria(cat: str) -> str:
    """Mapeia categoria para ícone representativo."""
    if not cat:
        return "🏷️"
    c = cat.lower()
    if any(k in c for k in ["aliment", "mercado", "super"]):
        return "🛒"
    if any(k in c for k in ["saúde", "farm", "medic", "dent", "consult"]):
        return "💊"
    if any(k in c for k in ["combust", "posto", "gasol", "etanol"]):
        return "⛽"
    if any(k in c for k in ["veículo", "carro", "ipva", "manut"]):
        return "🚗"
    if any(k in c for k in ["água", "copasa"]):
        return "💧"
    if any(k in c for k in ["luz", "cemig", "energ"]):
        return "⚡"
    if any(k in c for k in ["internet", "claro", "vivo", "celular"]):
        return "📱"
    if any(k in c for k in ["aluguel", "condom", "casa", "morad"]):
        return "🏠"
    if any(k in c for k in ["dívida", "emprést", "acordo", "bv", "banco"]):
        return "📁"
    if any(k in c for k in ["salário", "fernanda"]):
        return "💼"
    if any(k in c for k in ["99", "uber", "corrida"]):
        return "🚕"
    return "🏷️"


templates.env.filters["icone_cat"] = obter_icone_categoria


def obter_icone_categoria_svg(cat: str) -> str:
    """Retorna ícone SVG consistente da biblioteca do projeto (16-18px, traço uniforme 1.8)."""
    import markupsafe
    if not cat:
        svg = '<svg class="w-4 h-4 text-slate-400 dark:text-slate-500 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M9.568 3H5.25A2.25 2.25 0 0 0 3 5.25v4.318c0 .597.237 1.17.659 1.591l9.581 9.581c.699.699 1.78.872 2.607.33a18.095 18.095 0 0 0 5.223-5.223c.542-.827.369-1.908-.33-2.607L11.16 3.66A2.25 2.25 0 0 0 9.568 3Z"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M6 6h.008v.008H6V6Z"/></svg>'
        return markupsafe.Markup(svg)
    c = cat.lower()
    if any(k in c for k in ["aliment", "mercado", "super", "comida", "restaurante", "ifood"]):
        svg = '<svg class="w-4 h-4 text-emerald-500 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M2.25 3h1.386c.51 0 .955.343 1.087.835l.383 1.437M7.5 14.25a3 3 0 0 0-3 3h15.75m-12.75-3h11.218c1.121-2.3 2.1-4.684 2.924-7.138a60.114 60.114 0 0 0-16.536-1.84M7.5 14.25 5.106 5.272M6 20.25a.75.75 0 1 1-1.5 0 .75.75 0 0 1 1.5 0Zm12.75 0a.75.75 0 1 1-1.5 0 .75.75 0 0 1 1.5 0Z"/></svg>'
    elif any(k in c for k in ["saúde", "saude", "farm", "medic", "dent", "consult", "exame", "hospital"]):
        svg = '<svg class="w-4 h-4 text-rose-500 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M21 8.25c0-2.485-2.099-4.5-4.688-4.5-1.935 0-3.597 1.126-4.312 2.733-.715-1.607-2.377-2.733-4.313-2.733C5.1 3.75 3 5.765 3 8.25c0 7.22 9 12 9 12s9-4.78 9-12Z"/></svg>'
    elif any(k in c for k in ["combust", "posto", "gasol", "etanol"]):
        svg = '<svg class="w-4 h-4 text-amber-500 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M12 2.25c-3.75 5.25-6.75 9-6.75 12.75a6.75 6.75 0 0 0 13.5 0c0-3.75-3-7.5-6.75-12.75Z"/></svg>'
    elif any(k in c for k in ["veículo", "veiculo", "carro", "ipva", "manut", "moto", "oficina"]):
        svg = '<svg class="w-4 h-4 text-blue-500 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M8.25 18.75a1.5 1.5 0 0 1-3 0m3 0a1.5 1.5 0 0 0-3 0m3 0h6m-9 0H3.375a1.125 1.125 0 0 1-1.125-1.125V14.25m17.25 4.5a1.5 1.5 0 0 1-3 0m3 0a1.5 1.5 0 0 0-3 0m3 0h1.125c.621 0 1.129-.504 1.09-1.124a17.902 17.902 0 0 0-3.213-9.193 2.056 2.056 0 0 0-1.58-.86H14.25M16.5 18.75h-2.25m0-11.25V4.875c0-.621-.504-1.125-1.125-1.125H3.375c-.621 0-1.125.504-1.125 1.125v9.375"/></svg>'
    elif any(k in c for k in ["água", "agua", "copasa"]):
        svg = '<svg class="w-4 h-4 text-sky-500 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M12 2.25c-3.75 5.25-6.75 9-6.75 12.75a6.75 6.75 0 0 0 13.5 0c0-3.75-3-7.5-6.75-12.75Z"/></svg>'
    elif any(k in c for k in ["luz", "cemig", "energ", "energia"]):
        svg = '<svg class="w-4 h-4 text-amber-500 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="m3.75 13.5 10.5-11.25L12 10.5h8.25L9.75 21.75 12 13.5H3.75Z"/></svg>'
    elif any(k in c for k in ["internet", "claro", "vivo", "celular", "telefone"]):
        svg = '<svg class="w-4 h-4 text-indigo-500 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M10.5 1.5H8.25A2.25 2.25 0 0 0 6 3.75v16.5a2.25 2.25 0 0 0 2.25 2.25h7.5A2.25 2.25 0 0 0 18 20.25V3.75a2.25 2.25 0 0 0-2.25-2.25H13.5m-3 0V3h3V1.5m-3 0h3m-3 18.75h3"/></svg>'
    elif any(k in c for k in ["aluguel", "condom", "casa", "morad", "imóvel", "imovel"]):
        svg = '<svg class="w-4 h-4 text-emerald-500 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="m2.25 12 8.954-8.955c.44-.439 1.152-.439 1.591 0L21.75 12M4.5 9.75v10.125c0 .621.504 1.125 1.125 1.125H9.75v-4.875c0-.621.504-1.125 1.125-1.125h2.25c.621 0 1.125.504 1.125 1.125V21h4.125c.621 0 1.125-.504 1.125-1.125V9.75M8.25 21h8.25"/></svg>'
    elif any(k in c for k in ["dívida", "divida", "emprést", "emprest", "acordo", "bv", "banco", "cartão", "cartao"]):
        svg = '<svg class="w-4 h-4 text-indigo-500 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M2.25 8.25h19.5M2.25 9h19.5m-16.5 5.25h6m-6 2.25h3m-6.75 4.5h18a2.25 2.25 0 0 0 2.25-2.25V6.75A2.25 2.25 0 0 0 19.5 4.5h-18A2.25 2.25 0 0 0 0.75 6.75v10.5A2.25 2.25 0 0 0 3 19.5Z"/></svg>'
    elif any(k in c for k in ["salário", "salario", "fernanda", "renda", "receita", "pró-labore", "prolabore"]):
        svg = '<svg class="w-4 h-4 text-emerald-500 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M20.25 14.15v4.25c0 1.094-.787 2.036-1.872 2.18-2.087.277-4.216.42-6.378.42s-4.291-.143-6.378-.42c-1.085-.144-1.872-1.086-1.872-2.18v-4.25m16.5 0a2.18 2.18 0 0 0 .75-1.661V8.706c0-1.081-.768-2.015-1.837-2.175a48.114 48.114 0 0 0-3.413-.387m4.5 8.006c-.194.165-.42.295-.673.38A23.978 23.978 0 0 1 12 15.75c-2.648 0-5.195-.429-7.577-1.22a2.016 2.016 0 0 1-.673-.38m0 0A2.18 2.18 0 0 1 3 12.489V8.706c0-1.081.768-2.015 1.837-2.175a48.111 48.111 0 0 1 3.413-.387m7.5 0V5.25A2.25 2.25 0 0 0 13.5 3h-3a2.25 2.25 0 0 0-2.25 2.25v1.868m7.5 0a48.667 48.667 0 0 0-7.5 0"/></svg>'
    elif any(k in c for k in ["99", "uber", "corrida"]):
        svg = '<svg class="w-4 h-4 text-amber-500 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M8.25 18.75a1.5 1.5 0 0 1-3 0m3 0a1.5 1.5 0 0 0-3 0m3 0h6m-9 0H3.375a1.125 1.125 0 0 1-1.125-1.125V14.25m17.25 4.5a1.5 1.5 0 0 1-3 0m3 0a1.5 1.5 0 0 0-3 0m3 0h1.125c.621 0 1.129-.504 1.09-1.124a17.902 17.902 0 0 0-3.213-9.193 2.056 2.056 0 0 0-1.58-.86H14.25M16.5 18.75h-2.25m0-11.25V4.875c0-.621-.504-1.125-1.125-1.125H3.375c-.621 0-1.125.504-1.125 1.125v9.375"/></svg>'
    elif any(k in c for k in ["pagaleve", "paga leve", "compra", "vestuário", "loja"]):
        svg = '<svg class="w-4 h-4 text-purple-500 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M15.75 10.5V6a3.75 3.75 0 1 0-7.5 0v4.5m11.356-1.993 1.263 12c.07.665-.45 1.243-1.119 1.243H4.25a1.125 1.125 0 0 1-1.12-1.243l1.264-12A1.125 1.125 0 0 1 5.513 7.5h12.974c.576 0 1.059.435 1.119 1.007ZM8.625 10.5a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Zm7.5 0a.375.375 0 1 1-.75 0 .375.375 0 0 1 .75 0Z"/></svg>'
    else:
        svg = '<svg class="w-4 h-4 text-slate-400 dark:text-slate-500 shrink-0" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M9.568 3H5.25A2.25 2.25 0 0 0 3 5.25v4.318c0 .597.237 1.17.659 1.591l9.581 9.581c.699.699 1.78.872 2.607.33a18.095 18.095 0 0 0 5.223-5.223c.542-.827.369-1.908-.33-2.607L11.16 3.66A2.25 2.25 0 0 0 9.568 3Z"/><path stroke-linecap="round" stroke-linejoin="round" stroke-width="1.8" d="M6 6h.008v.008H6V6Z"/></svg>'
    return markupsafe.Markup(svg)


templates.env.filters["icone_cat_svg"] = obter_icone_categoria_svg


BANCOS_DISPONIVEIS = [
    {"codigo": "mercadopago.svg", "nome": "Mercado Pago"},
    {"codigo": "99pay.svg", "nome": "99Pay"},
    {"codigo": "carteira.svg", "nome": "Dinheiro / Carteira"},
    {"codigo": "nubank.svg", "nome": "Nubank"},
    {"codigo": "inter.svg", "nome": "Banco Inter"},
    {"codigo": "caixa.svg", "nome": "Caixa Econômica"},
    {"codigo": "itau.svg", "nome": "Itaú"},
    {"codigo": "bradesco.svg", "nome": "Bradesco"},
    {"codigo": "santander.svg", "nome": "Santander"},
    {"codigo": "bb.svg", "nome": "Banco do Brasil"},
    {"codigo": "c6.svg", "nome": "C6 Bank"},
    {"codigo": "picpay.svg", "nome": "PicPay"},
    {"codigo": "pagbank.svg", "nome": "PagBank"},
    {"codigo": "stone.svg", "nome": "Stone"},
    {"codigo": "sicoob.svg", "nome": "Sicoob"},
    {"codigo": "sicredi.svg", "nome": "Sicredi"},
    {"codigo": "cora.svg", "nome": "Cora"},
    {"codigo": "btg.svg", "nome": "BTG Pactual"},
    {"codigo": "xp.svg", "nome": "XP Investimentos"},
    {"codigo": "safra.svg", "nome": "Safra"},
    {"codigo": "bmg.svg", "nome": "BMG"},
    {"codigo": "original.svg", "nome": "Banco Original"},
    {"codigo": "cofrinho.svg", "nome": "Cofrinho / Reserva"}
]


def resolver_icone_banco(nome_ou_icone: str) -> str:
    """Mapeia nome de conta, cartão ou texto para o nome do arquivo SVG correspondente em static/img/bancos/."""
    if not nome_ou_icone:
        return "carteira.svg"
    s = str(nome_ou_icone).strip().lower()
    if s.endswith(".svg"):
        return s
    if "mercado" in s:
        return "mercadopago.svg"
    if "99" in s:
        return "99pay.svg"
    if "carteira" in s or "dinheiro" in s or "espécie" in s:
        return "carteira.svg"
    if "nu" in s:
        return "nubank.svg"
    if "inter" in s:
        return "inter.svg"
    if "caixa" in s or "cef" in s:
        return "caixa.svg"
    if "itau" in s or "itaú" in s:
        return "itau.svg"
    if "bradesco" in s:
        return "bradesco.svg"
    if "santander" in s:
        return "santander.svg"
    if "brasil" in s or " bb" in s or s == "bb":
        return "bb.svg"
    if "c6" in s:
        return "c6.svg"
    if "picpay" in s:
        return "picpay.svg"
    if "pagbank" in s or "pagseguro" in s:
        return "pagbank.svg"
    if "stone" in s:
        return "stone.svg"
    if "sicoob" in s:
        return "sicoob.svg"
    if "sicredi" in s:
        return "sicredi.svg"
    if "cora" in s:
        return "cora.svg"
    if "btg" in s:
        return "btg.svg"
    if "xp" in s:
        return "xp.svg"
    if "safra" in s:
        return "safra.svg"
    if "bmg" in s:
        return "bmg.svg"
    if "original" in s:
        return "original.svg"
    if "cofrinho" in s or "reserva" in s:
        return "cofrinho.svg"
    return "carteira.svg"


templates.env.filters["icone_banco"] = resolver_icone_banco


def obter_foco_hoje(conn: sqlite3.Connection, hoje_str: Optional[str] = None) -> Dict[str, Any]:
    """
    Retorna os dados unificados e oficiais do 'Foco de Hoje' (meta diária e turnos realizados).
    Fórmula: horas_planejadas * R$ 35,00/h (ganho médio de referência da 99).
    Utilizado de forma consistente tanto na Visão Geral quanto no Oikos Drive.
    """
    if hoje_str is None:
        hoje_str = date.today().strftime("%Y-%m-%d")
    cur = conn.cursor()
    cur.execute("SELECT valor FROM config_dashboard WHERE chave = 'horas_hoje_planejadas'")
    row_h_cfg = cur.fetchone()
    horas_hoje_meta = float(row_h_cfg[0]) if row_h_cfg and row_h_cfg[0] else 5.0
    taxa_hora_mercado = 35.0
    meta_bruta_hoje = round(horas_hoje_meta * taxa_hora_mercado, 2)

    cur.execute("""
        SELECT COALESCE(SUM(ganho_bruto), 0), COALESCE(SUM(horas), 0), COUNT(*), COALESCE(SUM(combustivel), 0)
        FROM turnos
        WHERE data = ?
    """, (hoje_str,))
    row_t_hoje = cur.fetchone()
    bruto_hoje = round(float(row_t_hoje[0] or 0.0), 2)
    horas_hoje_real = round(float(row_t_hoje[1] or 0.0), 2)
    qtd_turnos_hoje = int(row_t_hoje[2] or 0)
    comb_hoje = round(float(row_t_hoje[3] or 0.0), 2)
    liquido_hoje = round(bruto_hoje - comb_hoje, 2)

    pct_meta_hoje = min(100.0, round((bruto_hoje / meta_bruta_hoje * 100.0), 1)) if meta_bruta_hoje > 0 else 0.0
    restante_meta_hoje = max(0.0, round(meta_bruta_hoje - bruto_hoje, 2))
    horas_restantes = round(restante_meta_hoje / taxa_hora_mercado, 1) if restante_meta_hoje > 0 else 0.0

    return {
        "horas_hoje_meta": horas_hoje_meta,
        "taxa_hora_mercado": taxa_hora_mercado,
        "meta_bruta_hoje": meta_bruta_hoje,
        "bruto_hoje": bruto_hoje,
        "horas_hoje_real": horas_hoje_real,
        "qtd_turnos_hoje": qtd_turnos_hoje,
        "comb_hoje": comb_hoje,
        "liquido_hoje": liquido_hoje,
        "pct_meta_hoje": pct_meta_hoje,
        "restante_meta_hoje": restante_meta_hoje,
        "horas_restantes": horas_restantes
    }


PALETA_CORES_CATEGORIA = [
    "#0284c7", "#0d9488", "#10b981", "#f59e0b", "#f97316",
    "#ef4444", "#8b5cf6", "#ec4899", "#64748b", "#a855f7"
]

def calcular_curva_saldo_dashboard(conn: sqlite3.Connection, hoje: date) -> Dict[str, Any]:
    hoje_str = hoje.strftime("%Y-%m-%d")
    res_hoje = saldo_service.calcular_saldo_consolidado(conn, data_referencia=hoje_str)
    saldo_hoje = float(res_hoje.get("saldo_consolidado", 0.0))
    
    cur = conn.cursor()
    dt_inicio_hist = hoje - timedelta(days=7)
    cur.execute("""
        SELECT data, tipo, valor FROM transacoes
        WHERE data > ? AND data <= ? AND pago = 1
        ORDER BY data DESC
    """, (dt_inicio_hist.strftime("%Y-%m-%d"), hoje_str))
    movs_passadas = cur.fetchall()

    movs_por_data = {}
    for m in movs_passadas:
        d = str(m[0])[:10]
        val = float(m[2] or 0.0)
        tp = m[1]
        if d not in movs_por_data:
            movs_por_data[d] = 0.0
        if tp == "receita":
            movs_por_data[d] += val
        elif tp == "despesa":
            movs_por_data[d] -= val

    saldos_retro = {hoje_str: saldo_hoje}
    s_corrente = saldo_hoje
    for i in range(1, 8):
        d_ant = (hoje - timedelta(days=i)).strftime("%Y-%m-%d")
        d_depois = (hoje - timedelta(days=i - 1)).strftime("%Y-%m-%d")
        fluxo = movs_por_data.get(d_depois, 0.0)
        s_corrente = s_corrente - fluxo
        saldos_retro[d_ant] = round(s_corrente, 2)

    pontos = []
    # 7 dias de histórico
    for i in range(7, 0, -1):
        dt = hoje - timedelta(days=i)
        dt_s = dt.strftime("%Y-%m-%d")
        pontos.append({
            "data": dt.strftime("%d/%m"),
            "data_completa": dt_s,
            "saldo": saldos_retro.get(dt_s, saldo_hoje),
            "tipo": "realizado"
        })
    
    # Ponto de Hoje
    pontos.append({
        "data": hoje.strftime("%d/%m"),
        "data_completa": hoje_str,
        "saldo": saldo_hoje,
        "tipo": "hoje"
    })
    
    # 7 dias de Projeção
    cur = conn.cursor()
    limite_proj = hoje + timedelta(days=7)
    cur.execute("""
        SELECT data, tipo, valor FROM transacoes
        WHERE data > ? AND data <= ? AND (pago = 0 OR pago IS NULL)
        ORDER BY data ASC
    """, (hoje_str, limite_proj.strftime("%Y-%m-%d")))
    pendentes = cur.fetchall()
    
    saldo_acum = saldo_hoje
    for i in range(1, 8):
        df = hoje + timedelta(days=i)
        df_s = df.strftime("%Y-%m-%d")
        movs = [p for p in pendentes if p[0] == df_s]
        for m in movs:
            v = float(m[2] or 0.0)
            if m[1] == "receita":
                saldo_acum += v
            elif m[1] == "despesa":
                saldo_acum -= v
        pontos.append({
            "data": df.strftime("%d/%m"),
            "data_completa": df_s,
            "saldo": round(saldo_acum, 2),
            "tipo": "projetado"
        })
        
    valores = [p["saldo"] for p in pontos]
    min_v = min(valores) if valores else 0.0
    max_v = max(valores) if valores else 100.0
    
    return {
        "pontos": pontos,
        "saldo_hoje": saldo_hoje,
        "min_saldo": min_v,
        "max_saldo": max_v,
        "tem_historico": len(pontos) > 1
    }

def calcular_gastos_categoria_rosca(conn: sqlite3.Connection, inicio_mes: str, fim_mes: str) -> Dict[str, Any]:
    cur = conn.cursor()
    
    def apurar(filtro_pago=None):
        sql = """
            SELECT categoria, SUM(valor) as total, COUNT(*) as qtd
            FROM transacoes
            WHERE tipo = 'despesa' AND data >= ? AND data <= ?
        """
        params = [inicio_mes, fim_mes]
        if filtro_pago is not None:
            sql += " AND pago = ?"
            params.append(filtro_pago)
        sql += " GROUP BY categoria ORDER BY total DESC"
        cur.execute(sql, params)
        rows = cur.fetchall()
        tot = sum(float(r[1] or 0.0) for r in rows)
        
        categorias = []
        acum_pct = 0.0
        
        for i, r in enumerate(rows):
            val = float(r[1] or 0.0)
            pct = round((val / tot * 100.0), 1) if tot > 0 else 0.0
            cor = PALETA_CORES_CATEGORIA[i % len(PALETA_CORES_CATEGORIA)]
            
            start_angle = acum_pct * 3.6
            acum_pct += pct
            end_angle = min(360.0, acum_pct * 3.6)
            
            categorias.append({
                "categoria": r[0] or "Sem Categoria",
                "valor": val,
                "pct": pct,
                "qtd": r[2],
                "cor": cor,
                "start_angle": start_angle,
                "end_angle": end_angle
            })
            
        return {
            "total": tot,
            "categorias": categorias,
            "tem_dados": len(categorias) > 0
        }

    return {
        "pagas": apurar(filtro_pago=1),
        "todas": apurar(filtro_pago=None)
    }

def calcular_detalhamento_entradas_dashboard(conn: sqlite3.Connection, inicio_mes: str, fim_mes: str) -> Dict[str, Any]:
    cur = conn.cursor()
    cur.execute("""
        SELECT id, data, descricao, categoria, valor, conta
        FROM transacoes
        WHERE tipo = 'receita' AND pago = 1 AND data >= ? AND data <= ?
        ORDER BY data DESC
    """, (inicio_mes, fim_mes))
    rows = cur.fetchall()
    
    tot_rec = 0.0
    trabalho = 0.0
    emprestimos = 0.0
    outras = 0.0
    itens = []
    
    for r in rows:
        v = float(r[4] or 0.0)
        tot_rec += v
        desc = (r[2] or "").lower()
        cat = (r[3] or "").lower()
        
        if any(k in desc or k in cat for k in ["salário", "salario", "pró-labore", "pro-labore", "99", "uber", "turno", "chave"]):
            tp = "trabalho"
            trabalho += v
        elif any(k in desc or k in cat for k in ["empréstimo", "emprestimo", "financiamento", "crédito", "credito"]):
            tp = "emprestimo"
            emprestimos += v
        else:
            tp = "outras"
            outras += v
            
        itens.append({
            "id": r[0],
            "data": r[1],
            "descricao": r[2],
            "categoria": r[3],
            "valor": v,
            "conta": r[5],
            "tipo_classificacao": tp
        })
        
    return {
        "total_recebido": tot_rec,
        "trabalho_total": trabalho,
        "emprestimos_total": emprestimos,
        "outras_total": outras,
        "itens": itens,
        "qtd_itens": len(itens)
    }


def coletar_dados_dashboard() -> Dict[str, Any]:
    """Coleta e calcula todos os dados essenciais da Visão Geral de forma centralizada e performática."""
    conn = conectar_db()
    hoje = date.today()
    hoje_str = hoje.strftime("%Y-%m-%d")
    ano_atual = hoje.year
    mes_atual = hoje.month
    inicio_mes_str = f"{ano_atual}-{mes_atual:02d}-01"
    ultimo_dia = calendar.monthrange(ano_atual, mes_atual)[1]
    fim_mes_str = f"{ano_atual}-{mes_atual:02d}-{ultimo_dia:02d}"
    limite_7d_str = (hoje + timedelta(days=6)).strftime("%Y-%m-%d")
    dias_restantes_mes = max(1, ultimo_dia - hoje.day + 1)

    # 1. Saldo em Caixa Consolidado (via Serviço Centralizado)
    res_saldo = saldo_service.calcular_saldo_consolidado(conn)
    saldo_caixa = float(res_saldo.get("saldo_consolidado", 0.0))
    contas_lista = res_saldo.get("contas", [])

    mp_conta = next((c for c in contas_lista if "Mercado" in c["conta_nome"]), None)
    cart_conta = next((c for c in contas_lista if any(k in c["conta_nome"].lower() for k in ["dinheiro", "carteira"])), None)
    pay99_conta = next((c for c in contas_lista if any(k in c["conta_nome"].lower() for k in ["99pay", "99 pay", "saldo 99"])), None)
    mp_saldo = float(mp_conta["saldo_atual"]) if mp_conta else 40.0
    cart_saldo = float(cart_conta["saldo_atual"]) if cart_conta else 7.0
    pay99_saldo = float(pay99_conta["saldo_atual"]) if pay99_conta else 0.0

    contas_movimentacao = [
        {
            "id": c["conta_id"],
            "nome": c["conta_nome"],
            "tipo": c.get("tipo", "digital"),
            "saldo_atual": float(c["saldo_atual"]),
            "cor": c.get("cor", "#009ee3"),
            "icone": c.get("icone", "🏦"),
            "incluir_saldo_consolidado": c.get("incluir_saldo_consolidado", 1),
            "subtitulo": "Conta Principal" if "mercado" in c["conta_nome"].lower() else ("Ganhos Operação 99" if "99" in c["conta_nome"].lower() else ("Caixa Físico" if any(k in c["conta_nome"].lower() for k in ["carteira", "dinheiro"]) else "Conta Corrente"))
        }
        for c in contas_lista
        if c.get("tipo") != "cofrinho"
    ]

    # 2. Receita Mensal Consolidada (Critério rigoroso idêntico ao Planejamento: transações financeiras reais recebidas)
    cur = conn.cursor()
    cur.execute("""
        SELECT COALESCE(SUM(valor), 0) FROM transacoes
        WHERE tipo = 'receita' AND pago = 1 AND data >= ? AND data <= ?
    """, (inicio_mes_str, fim_mes_str))
    receita_mensal_total = float(cur.fetchone()[0] or 0.0)

    # Previsão explícita apenas se houver receita cadastrada a receber no período (sem suposições)
    cur.execute("""
        SELECT COALESCE(SUM(valor), 0) FROM transacoes
        WHERE tipo = 'receita' AND (pago = 0 OR pago IS NULL) AND data >= ? AND data <= ?
    """, (inicio_mes_str, fim_mes_str))
    receita_prevista_total = float(cur.fetchone()[0] or 0.0)

    # Discriminação informativa das receitas recebidas (se houver)
    cur.execute("""
        SELECT COALESCE(SUM(valor), 0) FROM transacoes
        WHERE tipo = 'receita' AND pago = 1 AND data >= ? AND data <= ?
          AND (descricao LIKE '%Fernanda%' OR categoria LIKE '%Fernanda%')
    """, (inicio_mes_str, fim_mes_str))
    row_sal = cur.fetchone()
    sal_fernanda = float(row_sal[0]) if (row_sal and row_sal[0] > 0) else 0.0

    # Produção Operacional da 99 (métrica de atividade do módulo Drive, segregada do fluxo de receitas financeiras)
    prod_99 = saldo_service.obter_producao_consolidada_99(conn, data_ref=hoje)
    fat_99_mes = float(prod_99.get("total_mes_bruto", 0.0))
    fat_99_semana = float(prod_99.get("semana", {}).get("bruto", 0.0))

    # 3. Despesas do Mês (Pagas com valor liquidado + Pendentes do Mês)
    cur.execute("""
        SELECT COALESCE(SUM(COALESCE(valor_pago, valor)), 0) FROM transacoes
        WHERE tipo = 'despesa' AND pago = 1 AND data >= ? AND data <= ?
    """, (inicio_mes_str, fim_mes_str))
    despesas_pagas_mes = float(cur.fetchone()[0] or 0.0)

    cur.execute("""
        SELECT COALESCE(SUM(valor), 0) FROM transacoes
        WHERE tipo = 'despesa' AND (pago = 0 OR pago IS NULL) AND data >= ? AND data <= ?
    """, (inicio_mes_str, fim_mes_str))
    despesas_pendentes_mes = float(cur.fetchone()[0] or 0.0)
    despesa_mensal_total = despesas_pagas_mes + despesas_pendentes_mes

    # 4. Meta do Dia e Produção de Hoje (via fonte unificada)
    foco_hoje = obter_foco_hoje(conn, hoje_str)
    horas_hoje_meta = foco_hoje["horas_hoje_meta"]
    meta_bruta_hoje = foco_hoje["meta_bruta_hoje"]
    bruto_hoje = foco_hoje["bruto_hoje"]
    horas_hoje_real = foco_hoje["horas_hoje_real"]
    qtd_turnos_hoje = foco_hoje["qtd_turnos_hoje"]
    comb_hoje = foco_hoje["comb_hoje"]
    liquido_hoje = foco_hoje["liquido_hoje"]
    pct_meta_hoje = foco_hoje["pct_meta_hoje"]
    restante_meta_hoje = foco_hoje["restante_meta_hoje"]

    # 5. Contas Atrasadas (Vencidas)
    cur.execute("""
        SELECT id, data, descricao, categoria, valor, conta, conta_id, COALESCE(titular, '') as titular
        FROM transacoes
        WHERE tipo = 'despesa' AND (pago = 0 OR pago IS NULL) AND data < ?
        ORDER BY data ASC, id ASC
    """, (hoje_str,))
    rows_atrasadas = cur.fetchall()
    atrasadas = []
    tot_atrasadas = 0.0
    for r in rows_atrasadas:
        val = float(r["valor"])
        tot_atrasadas += val
        dt_obj = datetime.datetime.strptime(str(r["data"])[:10], "%Y-%m-%d").date()
        dias_atraso = (hoje - dt_obj).days
        conta_raw = (r["conta"] or "").strip()
        conta_def = bool(conta_raw and conta_raw not in ("None", "A Confirmar"))
        atrasadas.append({
            "id": r["id"],
            "data": dt_obj.strftime("%d/%m"),
            "data_completa": dt_obj.strftime("%d/%m/%Y"),
            "descricao": r["descricao"],
            "categoria": r["categoria"],
            "valor": val,
            "conta": conta_raw if conta_def else "Mercado Pago",
            "conta_id": r["conta_id"],
            "conta_definida": conta_def,
            "dias_atraso": dias_atraso
        })

    # 6. Contas que Vencem Hoje
    cur.execute("""
        SELECT id, data, descricao, categoria, valor, conta, conta_id, COALESCE(titular, '') as titular
        FROM transacoes
        WHERE tipo = 'despesa' AND (pago = 0 OR pago IS NULL) AND data = ?
        ORDER BY id ASC
    """, (hoje_str,))
    rows_hoje = cur.fetchall()
    vence_hoje = []
    tot_vence_hoje = 0.0
    for r in rows_hoje:
        val = float(r["valor"])
        tot_vence_hoje += val
        conta_raw = (r["conta"] or "").strip()
        conta_def = bool(conta_raw and conta_raw not in ("None", "A Confirmar"))
        vence_hoje.append({
            "id": r["id"],
            "data": hoje.strftime("%d/%m"),
            "descricao": r["descricao"],
            "categoria": r["categoria"],
            "valor": val,
            "conta": conta_raw if conta_def else "Mercado Pago",
            "conta_id": r["conta_id"],
            "conta_definida": conta_def
        })

    # 7. Contas Próximos 7 Dias (apenas contagem e valor resumido)
    cur.execute("""
        SELECT COALESCE(SUM(valor), 0), COUNT(*)
        FROM transacoes
        WHERE tipo = 'despesa' AND (pago = 0 OR pago IS NULL) AND data > ? AND data <= ?
    """, (hoje_str, limite_7d_str))
    row_prox7 = cur.fetchone()
    tot_prox7 = float(row_prox7[0] or 0.0)
    qtd_prox7 = int(row_prox7[1] or 0)

    # 8. Missão Ativa da Semana (IPVA / Prioridade)
    try:
        missao = planejamento_service.obter_missao_ativa_semana(conn, mes_ano=f"{ano_atual}-{mes_atual:02d}", data_referencia=hoje)
    except Exception:
        missao = {"tem_missao": False}

    # 9. Cartão de Crédito
    cur.execute("SELECT id, nome, bandeira, limite_total, dia_vencimento FROM cartoes LIMIT 1")
    row_crd = cur.fetchone()
    cartao_info = None
    if row_crd:
        nome_crd = row_crd["nome"]
        cur.execute("""
            SELECT COALESCE(SUM(valor), 0) FROM transacoes
            WHERE (descricao LIKE ? OR conta = ?) AND data >= ? AND data <= ?
        """, (f"%{nome_crd}%", nome_crd, inicio_mes_str, fim_mes_str))
        gastos_crd = float(cur.fetchone()[0] or 0.0)
        lim_total = float(row_crd["limite_total"] or 0.0)
        lim_disp = max(0.0, lim_total - gastos_crd)
        cartao_info = {
            "nome": nome_crd,
            "bandeira": row_crd["bandeira"],
            "limite_total": lim_total,
            "limite_disponivel": lim_disp,
            "dia_vencimento": row_crd["dia_vencimento"]
        }

    # 10. Resumo Patrimonial
    try:
        import patrimonio_service
        resumo_patrimonio = patrimonio_service.obter_resumo_patrimonial(conn)
    except Exception:
        resumo_patrimonio = None

    # 11. Resumo Anual e Despesas Eventuais (com cache leve de 60s para evitar N+1 no dashboard)
    try:
        import planejamento_anual_service
        import time as _t_cal
        _cal_key = (ano_atual, mes_atual)
        _cal_cache = getattr(coletar_dados_dashboard, "_cal_cache", {})
        _hit = _cal_cache.get(_cal_key)
        if _hit and (_t_cal.time() - _hit[0]) < 60.0:
            cal_resumo = _hit[1]
        else:
            cal_resumo = planejamento_anual_service.obter_calendario_anual(conn, ano_atual, mes_atual)
            _cal_cache[_cal_key] = (_t_cal.time(), cal_resumo)
            coletar_dados_dashboard._cal_cache = _cal_cache
        proximas_despesas_resumo = [d for d in cal_resumo["todas_despesas"] if d["status"] != "paga"][:4]
        resumo_despesas_anuais = {
            "total_previsto": cal_resumo["total_geral_previsto"],
            "total_reservado": cal_resumo["total_geral_reservado"],
            "total_falta": cal_resumo["total_geral_falta"],
            "taxa_cobertura": cal_resumo["taxa_cobertura_global"],
            "proximas": proximas_despesas_resumo
        }
    except Exception:
        resumo_despesas_anuais = None

    # 12. Curva de Saldo (Histórico 7d + Projeção 7d)
    curva_saldo = calcular_curva_saldo_dashboard(conn, hoje)

    # 13. Gastos por Categoria (Rosca interativa Pagas vs Todas)
    gastos_categoria = calcular_gastos_categoria_rosca(conn, inicio_mes_str, fim_mes_str)

    # 14. Detalhamento e Segregação de Entradas Externas
    detalhes_entradas = calcular_detalhamento_entradas_dashboard(conn, inicio_mes_str, fim_mes_str)

    # 15. Resumo Consolidado Paga Leve
    try:
        cur.execute("""
            SELECT COALESCE(SUM(valor), 0), COUNT(*)
            FROM transacoes
            WHERE grupo_parcelamento IS NOT NULL AND (pago = 0 OR pago IS NULL) AND data >= ? AND data <= ?
        """, (inicio_mes_str, fim_mes_str))
        r_pl_mes = cur.fetchone()
        cur.execute("""
            SELECT COALESCE(SUM(valor), 0), COUNT(*)
            FROM transacoes
            WHERE grupo_parcelamento IS NOT NULL AND (pago = 0 OR pago IS NULL)
        """, ())
        r_pl_tot = cur.fetchone()
        pagaleve_resumo = {
            "mes_valor": float(r_pl_mes[0] or 0.0),
            "mes_qtd": int(r_pl_mes[1] or 0),
            "total_valor": float(r_pl_tot[0] or 0.0),
            "total_qtd": int(r_pl_tot[1] or 0),
            "limite_carlos": 300.0,
            "tem_compras": int(r_pl_tot[1] or 0) > 0
        }
    except Exception:
        pagaleve_resumo = {"mes_valor": 0.0, "mes_qtd": 0, "total_valor": 0.0, "total_qtd": 0, "limite_carlos": 300.0, "tem_compras": False}

    conn.close()

    dias_semana_pt = ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]
    nome_dia_hoje = dias_semana_pt[hoje.weekday()]
    meses_pt_dashboard = ["", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
    mes_nome_atual = meses_pt_dashboard[mes_atual] if 1 <= mes_atual <= 12 else "Mês"

    return {
        "hoje_str": hoje_str,
        "hoje_formatado": hoje.strftime("%d/%m/%Y"),
        "dia_semana": nome_dia_hoje,
        "mes_nome": mes_nome_atual,
        "ano": ano_atual,
        # Resumo da Casa
        "receita_mensal": receita_mensal_total,
        "receita_prevista": receita_prevista_total,
        "salario_fernanda": sal_fernanda,
        "fat_99_mes": fat_99_mes,
        "despesa_mensal": despesa_mensal_total,
        "despesas_pagas": despesas_pagas_mes,
        "despesas_pendentes": despesas_pendentes_mes,
        "saldo_caixa": saldo_caixa,
        "mp_saldo": mp_saldo,
        "cart_saldo": cart_saldo,
        "pay99_saldo": pay99_saldo,
        "contas": contas_movimentacao,
        # Meta do Dia
        "horas_hoje_meta": horas_hoje_meta,
        "meta_bruta_hoje": meta_bruta_hoje,
        "bruto_hoje": bruto_hoje,
        "horas_hoje_real": horas_hoje_real,
        "qtd_turnos_hoje": qtd_turnos_hoje,
        "liquido_hoje": liquido_hoje,
        "pct_meta_hoje": round(pct_meta_hoje, 1),
        "restante_meta_hoje": restante_meta_hoje,
        # Contas a Pagar
        "atrasadas": atrasadas,
        "tot_atrasadas": tot_atrasadas,
        "vence_hoje": vence_hoje,
        "tot_vence_hoje": tot_vence_hoje,
        "qtd_prox7": qtd_prox7,
        "tot_prox7": tot_prox7,
        # Extras
        "missao": missao,
        "cartao": cartao_info,
        "resumo_patrimonio": resumo_patrimonio,
        "resumo_despesas_anuais": resumo_despesas_anuais,
        "curva_saldo": curva_saldo,
        "gastos_categoria": gastos_categoria,
        "detalhes_entradas": detalhes_entradas,
        "pagaleve_resumo": pagaleve_resumo
    }


# =============================================================================
# ROTAS HTTP
# =============================================================================

@app.get("/", response_class=HTMLResponse)
def index(request: Request):
    dados = coletar_dados_dashboard()
    return templates.TemplateResponse(request=request, name="index.html", context={"d": dados, "active_tab": "visao_geral"})


# =============================================================================
# ROTAS: LANÇAMENTOS & EXTRATO
# =============================================================================

@app.get("/extrato", include_in_schema=False)
@app.get("/extrato/", include_in_schema=False)
async def rota_extrato_redirect(request: Request):
    """Redireciona permanentemente /extrato para /lancamentos preservando parâmetros de busca."""
    url = "/lancamentos"
    if request.url.query:
        url += f"?{request.url.query}"
    return RedirectResponse(url=url, status_code=301)



# ========================================================
# REGRAS RECORRENTES COTIDIANAS APROVADAS (OIKOS PESSOAL)
# ========================================================
RECORRENCIAS_APROVADAS_CONFIG = [
    {
        "descricao": "Copasa - Água e Esgoto",
        "categoria": "HABITAÇÃO",
        "subcategoria": "Água e Esgoto",
        "conta": "Mercado Pago",
        "dia": 1,
        "valor": 72.46
    },
    {
        "descricao": "CEMIG SIM - Energia",
        "categoria": "Energia",
        "subcategoria": "Eletricidade",
        "conta": "Mercado Pago",
        "dia": 9,
        "valor": 132.92
    },
    {
        "descricao": "Cemig",
        "categoria": "HABITAÇÃO",
        "subcategoria": "Eletricidade",
        "conta": "Mercado Pago",
        "dia": 27,
        "valor": 93.95
    },
    {
        "descricao": "Fatura Claro Controle Fernanda",
        "categoria": "HABITAÇÃO",
        "subcategoria": "Telefonia / Internet",
        "conta": "Mercado Pago",
        "dia": 10,
        "valor": 34.36
    },
    {
        "descricao": "YouCine",
        "categoria": "Streaming",
        "subcategoria": "Assinaturas",
        "conta": "Mercado Pago",
        "dia": 8,
        "valor": 24.90
    },
    {
        "descricao": "Assinatura Audible",
        "categoria": "Educação",
        "subcategoria": "Cursos/Livros",
        "conta": "Mercado Pago",
        "dia": 22,
        "valor": 19.90
    }
]

def materializar_recorrencias_aprovadas_mes(conn: sqlite3.Connection, ano: int, mes: int) -> int:
    """Garante de forma 100% idempotente que contas recorrentes aprovadas existam no mês solicitado, respeitando cancelamentos e exclusões."""
    cur = conn.cursor()
    prefixo_mes = f"{ano}-{mes:02d}-"
    inseridas = 0

    # Garantir existência das tabelas de auditoria de cancelamento e exclusão
    cur.execute("""
        CREATE TABLE IF NOT EXISTS regras_recorrentes_canceladas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            descricao TEXT NOT NULL,
            categoria TEXT,
            valor REAL,
            data_cancelamento TEXT NOT NULL,
            motivo TEXT,
            created_at TEXT
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS transacoes_excluidas_historico (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            transacao_id INTEGER,
            descricao TEXT NOT NULL,
            data_transacao TEXT,
            ano INTEGER,
            mes INTEGER,
            valor REAL,
            categoria TEXT,
            conta TEXT,
            data_exclusao TEXT NOT NULL
        )
    """)

    cur.execute("SELECT id, nome FROM contas_config WHERE nome = 'Mercado Pago'")
    r_c = cur.fetchone()
    cid_mp = r_c[0] if r_c else 1

    for rec in RECORRENCIAS_APROVADAS_CONFIG:
        desc = rec["descricao"]

        # Se foi cancelada a regra recorrente, pula
        cur.execute("""
            SELECT COUNT(*) FROM regras_recorrentes_canceladas
            WHERE LOWER(TRIM(descricao)) = LOWER(TRIM(?))
        """, (desc,))
        if cur.fetchone()[0] > 0:
            continue

        # Se o lançamento foi excluído deste ano/mês específico, pula
        cur.execute("""
            SELECT COUNT(*) FROM transacoes_excluidas_historico
            WHERE LOWER(TRIM(descricao)) = LOWER(TRIM(?))
              AND ano = ? AND mes = ?
        """, (desc, ano, mes))
        if cur.fetchone()[0] > 0:
            continue

        # Checar se já existe transação com descrição similar no mês (inclusive em faturas de cartão)
        cur.execute("""
            SELECT COUNT(*) FROM transacoes
            WHERE LOWER(TRIM(descricao)) = LOWER(TRIM(?))
              AND (data LIKE ? OR ref_externa LIKE ?)
        """, (desc, f"{prefixo_mes}%", f"data_compra:{prefixo_mes}%"))
        
        if cur.fetchone()[0] == 0:
            dia_str = f"{rec['dia']:02d}"
            dt_str = f"{prefixo_mes}{dia_str}"
            cur.execute("""
                INSERT INTO transacoes (
                    data, descricao, valor, tipo, categoria, subcategoria,
                    conta, conta_id, pago, status_pagamento, afeta_saldo_bancario
                ) VALUES (?, ?, ?, 'despesa', ?, ?, 'Mercado Pago', ?, 0, 'pendente', 1)
            """, (
                dt_str, desc, rec["valor"], rec["categoria"], rec["subcategoria"], cid_mp
            ))
            inseridas += 1

    if inseridas > 0:
        conn.commit()
    return inseridas


@app.get("/lancamentos", response_class=HTMLResponse)
async def pagina_lancamentos(
    request: Request,
    mes: Optional[int] = Query(None),
    ano: Optional[int] = Query(None),
    periodo: Optional[str] = Query(None),
    filtro: Optional[str] = Query(None),
    ordem: Optional[str] = Query(None)
):
    conn = conectar_db()
    hoje = date.today()

    if periodo and "-" in periodo:
        try:
            parts = periodo.strip().split("-")
            ano = int(parts[0])
            mes = int(parts[1])
        except Exception:
            pass

    if mes is None and ano is None:
        mes = hoje.month
        ano = hoje.year
    else:
        if ano is None:
            ano = hoje.year
        if mes is None or mes < 1 or mes > 12:
            mes = hoje.month

    materializar_parcelas_futuras_cartao(conn)
    MESES_PT = [
        "", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
    ]
    mes_nome = MESES_PT[mes]

    if mes == 1:
        mes_ant, ano_ant = 12, ano - 1
    else:
        mes_ant, ano_ant = mes - 1, ano

    if mes == 12:
        mes_prox, ano_prox = 1, ano + 1
    else:
        mes_prox, ano_prox = mes + 1, ano

    eh_mes_atual = (ano == hoje.year and mes == hoje.month)

    # Regra: Na ausência de preferência, use data crescente.
    ordem_req = (ordem or "").strip().lower()
    eh_decrescente = (ordem_req in ("decrescente", "desc"))
    ordem_atual = "decrescente" if eh_decrescente else "crescente"

    inicio_mes = f"{ano}-{mes:02d}-01"
    ultimo_dia = calendar.monthrange(ano, mes)[1]
    fim_mes = f"{ano}-{mes:02d}-{ultimo_dia:02d}"

    # Materializar de forma idempotente as contas recorrentes cotidianas aprovadas
    try:
        materializar_recorrencias_aprovadas_mes(conn, ano, mes)
    except Exception as e:
        print(f"Aviso ao materializar recorrencias: {e}")

    # Lista para o dropdown de saltar meses (ano anterior, atual e próximo)
    opcoes_periodo = []
    anos_disp = sorted(list({hoje.year - 1, hoje.year, ano, ano + 1}))
    for a in anos_disp:
        for m in range(1, 13):
            opcoes_periodo.append({
                "valor": f"{a}-{m:02d}",
                "mes": m,
                "ano": a,
                "label": f"{MESES_PT[m]} {a}",
                "selecionado": (a == ano and m == mes)
            })

    cur = conn.cursor()
    cur.execute("PRAGMA table_info(transacoes)")
    cols_tr = [c[1] if isinstance(c, tuple) else c["name"] for c in cur.fetchall()]
    if "data_liquidacao" not in cols_tr:
        cur.execute("ALTER TABLE transacoes ADD COLUMN data_liquidacao TEXT")
        conn.commit()
    if "subcategoria" not in cols_tr:
        cur.execute("ALTER TABLE transacoes ADD COLUMN subcategoria TEXT")
        conn.commit()

    # Identificar nomes de cartões cadastrados
    cur.execute("SELECT nome FROM cartoes")
    nomes_cartoes = set(r["nome"] for r in cur.fetchall())

    cur.execute("""
        SELECT id, COALESCE(data_liquidacao, data) as data_efetiva, data, data_liquidacao, descricao, valor, tipo, categoria, COALESCE(subcategoria, '') as subcategoria, conta, pago, grupo_parcelamento, numero_parcela, total_parcelas_compra,
               titular, COALESCE(juros, 0) as juros, COALESCE(desconto, 0) as desconto, COALESCE(motivo_ajuste, '') as motivo_ajuste, COALESCE(ref_externa, '') as ref_externa
        FROM transacoes
        WHERE (data >= ? AND data <= ?) OR (pago = 1 AND data_liquidacao >= ? AND data_liquidacao <= ?)
        ORDER BY COALESCE(data_liquidacao, data) DESC, id DESC
    """, (inicio_mes, fim_mes, inicio_mes, fim_mes))
    rows = cur.fetchall()

    hoje_str = hoje.strftime("%Y-%m-%d")
    tot_receitas = 0.0
    tot_despesas = 0.0

    # Mapa de abastecimentos vinculados para exibir badge de economia no extrato
    abast_map = {}
    try:
        cur.execute("PRAGMA table_info(veiculo_abastecimentos)")
        cols_ab = [c[1] if isinstance(c, tuple) else c["name"] for c in cur.fetchall()]
        if "app_desconto" not in cols_ab:
            cur.execute("ALTER TABLE veiculo_abastecimentos ADD COLUMN app_desconto TEXT DEFAULT 'Nenhum'")
            conn.commit()
        cur.execute("""
            SELECT transacao_id, valor_bruto, valor_pago, desconto, litros, COALESCE(app_desconto, 'Nenhum') as app_desconto
            FROM veiculo_abastecimentos
            WHERE transacao_id IS NOT NULL
        """)
        for ab in cur.fetchall():
            tid_ab = ab["transacao_id"]
            vp = float(ab["valor_pago"] or 0.0)
            vb = float(ab["valor_bruto"] or vp)
            ec = round(max(0.0, vb - vp), 2) if vb > vp else round(float(ab["desconto"] or 0.0), 2)
            if vb < vp + ec:
                vb = round(vp + ec, 2)
            pct = round((ec / vb) * 100.0, 1) if (vb > 0 and ec > 0) else 0.0
            app_nm = (ab["app_desconto"] or "").strip()
            if not app_nm or app_nm == "Nenhum":
                app_nm = "Posto / Outro"
            if ec > 0:
                abast_map[tid_ab] = f"Economia de {formatar_moeda_br(ec)} ({pct:.1f}%) via {app_nm}"
    except Exception:
        abast_map = {}

    # Dicionários de agrupamento
    grupos_cartao = {}     # chave: (conta, dt_str)
    grupos_pagaleve = {}   # chave: (dt_str, titular_str)
    itens_individuais = []

    for r in rows:
        val = float(r["valor"] or 0.0)
        tipo = r["tipo"] or "despesa"
        if tipo == "receita":
            tot_receitas += val
        elif tipo == "despesa":
            tot_despesas += val

        dt_str = str(r["data_efetiva"] or r["data"])[:10]
        try:
            dt_obj = datetime.datetime.strptime(dt_str, "%Y-%m-%d").date()
            dt_fmt = dt_obj.strftime("%d/%m")
        except Exception:
            dt_fmt = dt_str

        pago_flag = 1 if r["pago"] == 1 else 0
        is_atrasada = (tipo == "despesa" and pago_flag == 0 and dt_str < hoje_str)

        grp_str = str(r["grupo_parcelamento"] or "").strip()
        desc_str = str(r["descricao"] or "").strip()
        conta_str = str(r["conta"] or "Mercado Pago").strip()
        cat_str = str(r["categoria"] or "").strip()
        if not cat_str or cat_str.lower() in ("none", "null"):
            cat_str = "Sem categoria"
        subcat_str = str(r["subcategoria"] or "").strip()

        titular_str = str(r["titular"] or "").strip()
        if not titular_str or titular_str in ("A Confirmar", "None", ""):
            titular_str = "Carlos"

        is_pl = bool("pagaleve" in grp_str.lower() or "paga leve" in desc_str.lower() or "pagaleve" in desc_str.lower())
        is_cc = bool((conta_str in nomes_cartoes or "cartão" in conta_str.lower() or "cartao" in conta_str.lower()) 
                     and not is_pl and cat_str != "Pagamento de fatura" and tipo == "despesa")

        num_parc = r["numero_parcela"]
        tot_parc = r["total_parcelas_compra"]
        if is_pl:
            if not num_parc or not tot_parc:
                m_parc = re.search(r'(\d+)\s*/\s*(\d+)', desc_str)
                if m_parc:
                    num_parc = int(m_parc.group(1))
                    tot_parc = int(m_parc.group(2))
                else:
                    num_parc = 1
                    tot_parc = 4

        item_dict = {
            "id": r["id"],
            "data": dt_str,
            "data_formatada": dt_fmt,
            "descricao": desc_str,
            "valor": val,
            "tipo": tipo,
            "categoria": cat_str,
            "subcategoria": subcat_str,
            "conta": conta_str,
            "pago": pago_flag,
            "grupo_parcelamento": r["grupo_parcelamento"],
            "numero_parcela": num_parc,
            "total_parcelas_compra": tot_parc,
            "titular": titular_str,
            "is_pagaleve": is_pl,
            "pagaleve_link": f"/pagaleve#{grp_str}" if grp_str else "/pagaleve",
            "juros": float(r["juros"] or 0.0),
            "desconto": float(r["desconto"] or 0.0),
            "motivo_ajuste": r["motivo_ajuste"] or "",
            "eh_passada": False,
            "is_atrasada": is_atrasada,
            "economia_badge": "",
            "ref_externa": r["ref_externa"] if "ref_externa" in r.keys() else ""
        }

        if is_cc:
            # Agrupar compras de cartão por fatura do cartão
            chave_cc = (conta_str, dt_str)
            if chave_cc not in grupos_cartao:
                cid_clean = re.sub(r'[^a-zA-Z0-9]', '_', conta_str)
                grupos_cartao[chave_cc] = {
                    "is_grupo": True,
                    "tipo_grupo": "cartao",
                    "grupo_id": f"cartao_{cid_clean}_{dt_str.replace('-', '')}",
                    "nome_cartao": conta_str,
                    "descricao": f"Fatura {conta_str}",
                    "categoria": "Cartão de Crédito",
                    "subcategoria": f"Vencimento {dt_fmt}",
                    "conta": conta_str,
                    "data": dt_str,
                    "data_formatada": dt_fmt,
                    "itens": [],
                    "total": 0.0,
                    "valor_pago": 0.0,
                    "valor_pendente": 0.0,
                    "link_origem": "/cartoes"
                }
            grupos_cartao[chave_cc]["itens"].append(item_dict)
            grupos_cartao[chave_cc]["total"] += val
            if pago_flag == 1:
                grupos_cartao[chave_cc]["valor_pago"] += val
            else:
                grupos_cartao[chave_cc]["valor_pendente"] += val

        elif is_pl:
            # Agrupar parcelas Paga Leve por data de vencimento, titular e conta
            chave_pl = (dt_str, titular_str, conta_str)
            if chave_pl not in grupos_pagaleve:
                tit_clean = re.sub(r'[^a-zA-Z0-9]', '_', titular_str)
                cta_clean = re.sub(r'[^a-zA-Z0-9]', '_', conta_str)
                grupos_pagaleve[chave_pl] = {
                    "is_grupo": True,
                    "tipo_grupo": "pagaleve",
                    "grupo_id": f"pagaleve_{tit_clean}_{cta_clean}_{dt_str.replace('-', '')}",
                    "titular": titular_str,
                    "descricao": f"Paga Leve • {titular_str}",
                    "categoria": "Paga Leve",
                    "subcategoria": f"Vencimento {dt_fmt}",
                    "conta": conta_str,
                    "data": dt_str,
                    "data_formatada": dt_fmt,
                    "itens": [],
                    "total": 0.0,
                    "valor_pago": 0.0,
                    "valor_pendente": 0.0,
                    "link_origem": f"/pagaleve#{grp_str}" if grp_str else "/pagaleve"
                }
            grupos_pagaleve[chave_pl]["itens"].append(item_dict)
            grupos_pagaleve[chave_pl]["total"] += val
            if pago_flag == 1:
                grupos_pagaleve[chave_pl]["valor_pago"] += val
            else:
                grupos_pagaleve[chave_pl]["valor_pendente"] += val

        else:
            item_dict["is_grupo"] = False
            itens_individuais.append(item_dict)

    # Consolidar grupos de cartão (uma linha por cartão e fatura)
    lista_grupos = []
    for g in list(grupos_cartao.values()):
        tot_g = round(g["total"], 2)
        pago_g = round(g["valor_pago"], 2)
        pend_g = round(g["valor_pendente"], 2)
        qtd = len(g["itens"])
        g["total"] = tot_g
        g["valor"] = tot_g
        g["valor_pago"] = pago_g
        g["valor_pendente"] = pend_g
        g["qtd_itens"] = qtd
        g["descricao"] = f"Fatura {g['nome_cartao']}"
        if pend_g == 0.0:
            g["situacao"] = "paga"
            g["pago"] = 1
            g["is_atrasada"] = False
        elif pago_g > 0.0 and pend_g > 0.0:
            g["situacao"] = "parcial"
            g["pago"] = 0
            g["is_atrasada"] = (g["data"] < hoje_str)
        else:
            g["situacao"] = "pendente"
            g["pago"] = 0
            g["is_atrasada"] = (g["data"] < hoje_str)

        g["transacao_ids"] = [it["id"] for it in g["itens"]]
        g["transacao_ids_pendentes"] = [it["id"] for it in g["itens"] if it["pago"] == 0]
        g["transacao_ids_pagos"] = [it["id"] for it in g["itens"] if it["pago"] == 1]
        
        # Texto consolidado para busca
        partes_busca = [g["nome_cartao"], "fatura", "cartão", "cartao"]
        for it in g["itens"]:
            partes_busca.extend([it["descricao"], it["categoria"], it["subcategoria"]])
        g["texto_busca"] = " ".join(partes_busca).lower()
        lista_grupos.append(g)

    # Consolidar grupos Paga Leve:
    # Agrupar apenas quando houver 2 ou mais parcelas da mesma conta/responsável e na mesma data completa de vencimento.
    # Quando houver uma única parcela, apresentar como linha normal.
    for g in list(grupos_pagaleve.values()):
        itens_g = g["itens"]
        qtd = len(itens_g)
        if qtd == 1:
            # Parcela única: linha normal, descrição e categoria originais da compra
            item_unico = itens_g[0]
            item_unico["is_grupo"] = False
            itens_individuais.append(item_unico)
        else:
            # Duas ou mais parcelas: grupo real consolidado
            tot_g = round(g["total"], 2)
            pago_g = round(g["valor_pago"], 2)
            pend_g = round(g["valor_pendente"], 2)
            g["total"] = tot_g
            g["valor"] = tot_g
            g["valor_pago"] = pago_g
            g["valor_pendente"] = pend_g
            g["qtd_itens"] = qtd
            g["descricao"] = f"Paga Leve • {g['titular']}"
            
            # Categoria: se todas forem iguais, usa a categoria comum; senão 'Categorias diversas'
            cats = [it["categoria"] for it in itens_g if it.get("categoria")]
            cats_unicas = sorted(list(set(cats)))
            if len(cats_unicas) == 1:
                g["categoria"] = cats_unicas[0]
                subcats = [it["subcategoria"] for it in itens_g if it.get("subcategoria")]
                subcats_unicas = sorted(list(set(subcats)))
                if len(subcats_unicas) == 1 and subcats_unicas[0]:
                    g["subcategoria"] = subcats_unicas[0]
                else:
                    g["subcategoria"] = f"Vencimento {g['data_formatada']}"
            else:
                g["categoria"] = "Categorias diversas"
                g["subcategoria"] = f"Vencimento {g['data_formatada']}"

            if pend_g == 0.0:
                g["situacao"] = "paga"
                g["pago"] = 1
                g["is_atrasada"] = False
            elif pago_g > 0.0 and pend_g > 0.0:
                g["situacao"] = "parcial"
                g["pago"] = 0
                g["is_atrasada"] = (g["data"] < hoje_str)
            else:
                g["situacao"] = "pendente"
                g["pago"] = 0
                g["is_atrasada"] = (g["data"] < hoje_str)

            g["transacao_ids"] = [it["id"] for it in g["itens"]]
            g["transacao_ids_pendentes"] = [it["id"] for it in g["itens"] if it["pago"] == 0]
            g["transacao_ids_pagos"] = [it["id"] for it in g["itens"] if it["pago"] == 1]
            
            # Texto consolidado para busca
            partes_busca = ["pagaleve", "paga leve", g["titular"], g["categoria"]]
            for it in g["itens"]:
                partes_busca.extend([it["descricao"], it["categoria"], it["subcategoria"], f"parcela {it['numero_parcela']}/{it['total_parcelas_compra']}"])
            g["texto_busca"] = " ".join(partes_busca).lower()
            lista_grupos.append(g)

    # Mesclar lista de apresentação e ordenar por data completa com critério de desempate estável
    transacoes = itens_individuais + lista_grupos
    def obter_chave_ordem(item):
        # Data completa no formato ISO YYYY-MM-DD (nunca dd/mm)
        dt_iso = str(item.get("data") or "")[:10]
        # Desempate determinístico: grupos primeiro, depois por ID e descrição
        eh_grupo = 0 if item.get("is_grupo") else 1
        item_id = int(item.get("id") or 0)
        desc = str(item.get("descricao") or "")
        return (dt_iso, eh_grupo, item_id, desc)

    transacoes.sort(key=obter_chave_ordem, reverse=eh_decrescente)

    # Contas atrasadas de meses anteriores: despesas pendentes com vencimento anterior ao mês selecionado
    cur.execute("""
        SELECT id, data, descricao, valor, tipo, categoria, COALESCE(subcategoria, '') as subcategoria, conta, pago, grupo_parcelamento, numero_parcela, total_parcelas_compra,
               titular, COALESCE(juros, 0) as juros, COALESCE(desconto, 0) as desconto, COALESCE(motivo_ajuste, '') as motivo_ajuste, COALESCE(ref_externa, '') as ref_externa
        FROM transacoes
        WHERE tipo = 'despesa' AND (pago = 0 OR pago IS NULL) AND data < ?
        ORDER BY data ASC, id ASC
    """, (inicio_mes,))
    rows_atrasadas = cur.fetchall()

    transacoes_atrasadas = []
    tot_atrasadas = 0.0

    for r in rows_atrasadas:
        val = float(r["valor"] or 0.0)
        tot_atrasadas += val
        dt_str = str(r["data"])[:10]
        try:
            dt_obj = datetime.datetime.strptime(dt_str, "%Y-%m-%d").date()
            dt_fmt = dt_obj.strftime("%d/%m/%Y")
        except Exception:
            dt_fmt = dt_str

        grp_str = str(r["grupo_parcelamento"] or "").strip()
        desc_str = str(r["descricao"] or "").strip()
        is_pl = bool("pagaleve" in grp_str.lower() or "paga leve" in desc_str.lower() or "pagaleve" in desc_str.lower())

        num_parc = r["numero_parcela"]
        tot_parc = r["total_parcelas_compra"]
        if is_pl:
            if not num_parc or not tot_parc:
                m_parc = re.search(r'(\d+)\s*/\s*(\d+)', desc_str)
                if m_parc:
                    num_parc = int(m_parc.group(1))
                    tot_parc = int(m_parc.group(2))
                else:
                    num_parc = 1
                    tot_parc = 4

        titular_str = str(r["titular"] or "").strip()
        if not titular_str or titular_str in ("A Confirmar", "None", ""):
            titular_str = "Carlos"

        cat_str = str(r["categoria"] or "").strip()
        if not cat_str or cat_str.lower() in ("none", "null"):
            cat_str = "Sem categoria"

        transacoes_atrasadas.append({
            "id": r["id"],
            "data": dt_str,
            "data_formatada": dt_fmt,
            "descricao": desc_str,
            "valor": val,
            "tipo": "despesa",
            "categoria": cat_str,
            "subcategoria": r["subcategoria"] or "",
            "conta": r["conta"] or "Mercado Pago",
            "pago": 0,
            "grupo_parcelamento": r["grupo_parcelamento"],
            "numero_parcela": num_parc,
            "total_parcelas_compra": tot_parc,
            "titular": titular_str,
            "is_pagaleve": is_pl,
            "pagaleve_link": f"/pagaleve#{grp_str}" if grp_str else "/pagaleve",
            "juros": float(r["juros"] or 0.0),
            "desconto": float(r["desconto"] or 0.0),
            "motivo_ajuste": r["motivo_ajuste"] or "",
            "eh_passada": True,
            "is_atrasada": True,
            "ref_externa": r["ref_externa"] if "ref_externa" in r.keys() else ""
        })

    # Contagem estrita e dinâmica de despesas atrasadas reais no SQLite (vencimento < hoje e não pagas)
    cur.execute("""
        SELECT COUNT(*) FROM transacoes
        WHERE tipo = 'despesa' AND (pago = 0 OR pago IS NULL) AND data < ?
    """, (hoje_str,))
    qtd_atrasadas = int(cur.fetchone()[0] or 0)

    # Saldo consolidado das contas ativas (reaproveitando saldo_service)
    res_saldo = saldo_service.calcular_saldo_consolidado(conn)
    saldo_atual_disponivel = float(res_saldo.get("saldo_consolidado", 0.0))
    contas_ativas_resumo = [
        {"nome": c["conta_nome"], "saldo": float(c["saldo_atual"])}
        for c in res_saldo.get("contas", [])
        if c.get("tipo") != "cofrinho" and c.get("incluir_saldo_consolidado", 1) == 1
    ]

    cur.execute("SELECT id, nome, tipo, icone, cor FROM contas_config WHERE tipo != 'cofrinho' ORDER BY id ASC")
    contas_bancarias = [dict(r) for r in cur.fetchall()]

    cur.execute("SELECT id, nome, bandeira, titular, dia_fechamento, dia_vencimento FROM cartoes ORDER BY id ASC")
    cartoes_credito = [dict(r) for r in cur.fetchall()]

    conn.close()
    saldo_periodo = tot_receitas - tot_despesas

    return templates.TemplateResponse(
        request=request,
        name="lancamentos.html",
        context={
            "transacoes": transacoes,
            "transacoes_atrasadas": transacoes_atrasadas,
            "qtd_atrasadas": qtd_atrasadas,
            "total_atrasadas": tot_atrasadas,
            "total_receitas": tot_receitas,
            "total_despesas": tot_despesas,
            "saldo_periodo": saldo_periodo,
            "saldo_atual_disponivel": saldo_atual_disponivel,
            "saldo_consolidado": saldo_atual_disponivel,
            "contas_ativas_resumo": contas_ativas_resumo,
            "contas_bancarias": contas_bancarias,
            "cartoes_credito": cartoes_credito,
            "mes": mes,
            "ano": ano,
            "hoje_formatado": hoje.strftime("%d/%m/%Y"),
            "mes_nome": mes_nome,
            "mes_ant": mes_ant,
            "ano_ant": ano_ant,
            "mes_prox": mes_prox,
            "ano_prox": ano_prox,
            "eh_mes_atual": eh_mes_atual,
            "opcoes_periodo": opcoes_periodo,
            "filtro_inicial": filtro or "",
            "hoje_str": hoje_str,
            "categorias_subcategorias": CATEGORIAS_SUBCATEGORIAS,
            "categorias_subcategorias_json": json.dumps(CATEGORIAS_SUBCATEGORIAS, ensure_ascii=False),
            "ordem_atual": ordem_atual,
            "active_tab": "lancamentos"
        }
    )



def obter_hierarquia_cerbasi(conn):
    """
    Retorna a hierarquia oficial Cerbasi (Categoria -> Lista de Subcategorias)
    diretamente da base SQLite (grupos_categoria e subcategorias), sem duplicações.
    """
    c = conn.cursor()
    c.execute("SELECT id, nome FROM grupos_categoria WHERE tipo = 'despesa' ORDER BY ordem, id")
    grupos = c.fetchall()
    
    hierarquia = {}
    for gid, gnom in grupos:
        c.execute("SELECT nome FROM subcategorias WHERE grupo_id = ? ORDER BY ordem, id", (gid,))
        subs = [r[0] for r in c.fetchall() if r[0]]
        hierarquia[gnom] = subs
        
    alias_map = {
        "Habitação": hierarquia.get("Habitação", ["Água (Copasa)", "Energia (CEMIG + CEMIG SIM)", "Internet Residencial", "Telefone (Fernanda)", "Manutenção e Reparos", "Outros Habitação"]),
        "Moradia/Habitação": hierarquia.get("Habitação", ["Água (Copasa)", "Energia (CEMIG + CEMIG SIM)", "Internet Residencial", "Telefone (Fernanda)", "Manutenção e Reparos"]),
        "Moradia/Contas": hierarquia.get("Habitação", ["Energia/CEMIG", "Telefone/Internet/Claro", "Água/Copasa", "Outros"]),
        "Alimentação": hierarquia.get("Alimentação", ["Supermercado / Feira", "Padaria", "Delivery (iFood / 99Food)"]),
        "Saúde": hierarquia.get("Saúde", ["Medicamentos", "Plano de Saúde", "Médicos / Consultas", "Academia / Wellhub"]),
        "Medicamentos / Saúde": hierarquia.get("Saúde", ["Medicamentos", "Plano de Saúde", "Farmácia"]),
        "Transporte": ["Combustível", "Manutenção Veículo", "Táxi / Uber", "Estacionamento / Rotativo", "Seguro / IPVA"],
        "Transporte Pessoal": hierarquia.get("Transporte Pessoal", ["Combustível", "Manutenção Veículo", "Táxi / Uber", "Seguro"]),
        "Chaves Transportes": hierarquia.get("Chaves Transportes", ["Combustível (Trabalho)", "Manutenção Operacional", "Alimentação na Rua"]),
        "Educação": hierarquia.get("Educação", ["Pós-Graduação Fernanda", "Cursos / TI", "Livros / Assinaturas"]),
        "Dívidas": hierarquia.get("Dívidas", ["Acordo BV", "Juros / Taxas de Empréstimo", "Empréstimos", "Outras Dívidas"]),
        "Empréstimos": hierarquia.get("Dívidas", ["Empréstimo Cartão", "Juros / Taxas de Empréstimo", "Acordo BV", "Outras Dívidas"]),
        "Juros/Encargos": ["Juros / Taxas de Empréstimo", "Encargos Cartão", "Juros Empréstimo Cartão", "Multa"],
        "Lazer": hierarquia.get("Lazer", ["Restaurante / Lanche fora", "Streaming / Entretenimento", "Viagens / Passeios"]),
        "Pedro": hierarquia.get("Pedro", ["Higiene / Fraldas", "Escola / Material", "Roupas / Brinquedos"]),
        "Pessoal — Carlos": hierarquia.get("Pessoal — Carlos", ["Barbearia", "Vestuário Carlos", "Higiene / Farmácia Carlos"]),
        "Pessoal — Fernanda": hierarquia.get("Pessoal — Fernanda", ["Cabelo / Beleza Fernanda", "Vestuário Fernanda", "Cosméticos"]),
        "Eventual": hierarquia.get("Eventual", ["Presentes do Mês", "Compras Diversas"]),
        "Outros": ["Compras Diversas", "Presentes", "Outros Habitação", "Geral"]
    }
    
    for k, v in alias_map.items():
        if k not in hierarquia or not hierarquia[k]:
            hierarquia[k] = v

    return hierarquia


# Estrutura hierárquica Categoria -> Subcategoria (Categorias e subcategorias)
CATEGORIAS_SUBCATEGORIAS: Dict[str, List[str]] = {
    "Alimentação": [
        "Supermercado",
        "Padaria",
        "Feira/Sacolão",
        "Almoço/Marmitex",
        "Lanche",
        "Restaurante"
    ],
    "Transporte": [
        "Combustível",
        "Transporte Fernanda/Escola",
        "Manutenção",
        "Estacionamento",
        "Taxa Operação"
    ],
    "Moradia/Contas": [
        "Energia/CEMIG",
        "Telefone/Internet/Claro",
        "Assinaturas/Google One",
        "Água/Copasa",
        "PagaLeve",
        "Acordo BV",
        "Outros"
    ],
    "Pessoal": [
        "Doces/Mimos",
        "Saúde/Farmácia",
        "PagaLeve",
        "Barbearia/Cuidados",
        "Outros"
    ],
    "Saúde": [
        "Saúde/Farmácia",
        "Medicamentos",
        "Consultas/Exames"
    ],
    "Combustível": [
        "Etanol",
        "Gasolina",
        "GNV"
    ],
    "Transferência": [
        "Dívida Cartão PicPay",
        "Transferência Entre Contas",
        "Aporte Cofrinho"
    ],
    "99 Produção": [
        "Corridas Online (99Pay)",
        "Corridas Dinheiro/Pix",
        "Bônus / Incentivos"
    ],
    "Salário": [
        "Salário Mensal",
        "Adiantamento / Vale",
        "Renda Extra"
    ]
}


def converter_valor_monetario(val: Any, default: float = 0.0) -> float:
    """Converte valores com vírgula ou ponto (ex: '50,00', '1.250,50', '50.00', 50) para float seguro."""
    if val is None:
        return default
    if isinstance(val, (int, float)):
        return float(val)
    val_str = str(val).strip()
    if not val_str:
        return default
    val_str = val_str.replace("R$", "").replace("r$", "").strip()
    if "." in val_str and "," in val_str:
        val_str = val_str.replace(".", "").replace(",", ".")
    elif "," in val_str:
        val_str = val_str.replace(",", ".")
    try:
        return round(float(val_str), 2)
    except (ValueError, TypeError):
        return default


def resolver_conta_bancaria(conn: sqlite3.Connection, conta_param: Any) -> Tuple[int, str]:
    """
    Resolve de forma determinística e segura uma conta bancária a partir de ID estável ou nome humano:
    - Separa identificador interno, nome humano e arquivo de ícone.
    - Sanitiza qualquer texto recebido removendo resíduos de arquivos de ícone (.svg, .png), HTML ou emojis.
    - Garante que NUNCA seja gravado nome de arquivo visual (*.svg) ou HTML no campo conta de transações.
    - Retorna sempre uma tupla (conta_id: int, conta_nome: str) com o nome humano canônico (ex.: 1779, '99Pay').
    """
    if conta_param is None:
        return 1, "Mercado Pago"

    cur = conn.cursor()
    c_raw = str(conta_param).strip()
    
    # 1. Se for numérico ou puder ser convertido para int, busca por ID diretamente
    try:
        if c_raw.lower().startswith("cartao_"):
            cid_crd = int(c_raw.split("_")[1])
            cur.execute("SELECT id, nome FROM cartoes WHERE id = ?", (cid_crd,))
            r_crd = cur.fetchone()
            if r_crd:
                return int(r_crd["id"] if isinstance(r_crd, sqlite3.Row) else r_crd[0]), str(r_crd["nome"] if isinstance(r_crd, sqlite3.Row) else r_crd[1]).strip()

        cid_int = int(c_raw)
        cur.execute("SELECT id, nome FROM contas_config WHERE id = ?", (cid_int,))
        row = cur.fetchone()
        if row:
            return int(row["id"] if isinstance(row, sqlite3.Row) else row[0]), str(row["nome"] if isinstance(row, sqlite3.Row) else row[1]).strip()

        cur.execute("SELECT id, nome FROM cartoes WHERE id = ?", (cid_int,))
        r_crd = cur.fetchone()
        if r_crd:
            return int(r_crd["id"] if isinstance(r_crd, sqlite3.Row) else r_crd[0]), str(r_crd["nome"] if isinstance(r_crd, sqlite3.Row) else r_crd[1]).strip()
    except (ValueError, TypeError):
        pass

    # 2. Sanitiza o texto removendo nomes de arquivo de ícone (.svg, .png) que possam ter vazado
    c_limpo = re.sub(r'[\w\-]+\.(svg|png)', '', c_raw, flags=re.IGNORECASE)
    # Remove emojis comuns de prefixo e caracteres especiais
    c_limpo = re.sub(r'[^\w\s\/\-]', '', c_limpo).strip()
    c_limpo = re.sub(r'\s+', ' ', c_limpo).strip()
    if not c_limpo:
        c_limpo = c_raw

    # 3. Busca exata por nome em contas_config ou cartoes
    cur.execute("SELECT id, nome FROM contas_config WHERE LOWER(TRIM(nome)) = LOWER(TRIM(?))", (c_limpo,))
    row = cur.fetchone()
    if row:
        return int(row["id"] if isinstance(row, sqlite3.Row) else row[0]), str(row["nome"] if isinstance(row, sqlite3.Row) else row[1]).strip()

    cur.execute("SELECT id, nome FROM cartoes WHERE LOWER(TRIM(nome)) = LOWER(TRIM(?))", (c_limpo,))
    row_crd = cur.fetchone()
    if row_crd:
        return int(row_crd["id"] if isinstance(row_crd, sqlite3.Row) else row_crd[0]), str(row_crd["nome"] if isinstance(row_crd, sqlite3.Row) else row_crd[1]).strip()

    # 4. Busca parcial por palavras-chave canônicas
    c_low = c_limpo.lower()
    if "99" in c_low:
        cur.execute("SELECT id, nome FROM contas_config WHERE LOWER(nome) LIKE '%99%'")
        row = cur.fetchone()
        if row:
            return int(row["id"] if isinstance(row, sqlite3.Row) else row[0]), str(row["nome"] if isinstance(row, sqlite3.Row) else row[1]).strip()
        return 1779, "99Pay"
    elif "carteira" in c_low or "dinheiro" in c_low:
        cur.execute("SELECT id, nome FROM contas_config WHERE LOWER(nome) LIKE '%carteira%' OR LOWER(nome) LIKE '%dinheiro%'")
        row = cur.fetchone()
        if row:
            return int(row["id"] if isinstance(row, sqlite3.Row) else row[0]), str(row["nome"] if isinstance(row, sqlite3.Row) else row[1]).strip()
        return 2, "Dinheiro / Carteira"
    elif "mercado" in c_low and "card" not in c_low:
        cur.execute("SELECT id, nome FROM contas_config WHERE LOWER(nome) LIKE '%mercado pago%'")
        row = cur.fetchone()
        if row:
            return int(row["id"] if isinstance(row, sqlite3.Row) else row[0]), str(row["nome"] if isinstance(row, sqlite3.Row) else row[1]).strip()
        return 1, "Mercado Pago"

    # Fallback final seguro para Mercado Pago (conta principal)
    cur.execute("SELECT id, nome FROM contas_config WHERE id = 1")
    row_default = cur.fetchone()
    if row_default:
        return 1, str(row_default["nome"] if isinstance(row_default, sqlite3.Row) else row_default[1]).strip()
    return 1, "Mercado Pago"


@app.post("/api/lancamentos")
async def api_criar_lancamento(
    data: str = Form(...),
    tipo: str = Form(...),
    valor: Any = Form(...),
    descricao: str = Form(...),
    categoria: str = Form(...),
    subcategoria: Optional[str] = Form(""),
    conta: str = Form(...),
    pago: Optional[int] = Form(0),
    id: Optional[int] = Form(None),
    juros: Optional[Any] = Form(0.0),
    desconto: Optional[Any] = Form(0.0),
    motivo_ajuste: Optional[str] = Form(""),
    escopo_edicao: Optional[str] = Form("somente_esta"),
    parcelas: Optional[int] = Form(1),
    fatura_destino: Optional[str] = Form("atual"),
    responsavel: Optional[str] = Form(None),
    split_pagamento: Optional[Any] = Form(0),
    conta_2: Optional[str] = Form(None),
    valor_1: Optional[Any] = Form(None),
    valor_2: Optional[Any] = Form(None)
):
    """Insere ou atualiza transação de receita ou despesa no banco SQLite com Categoria, Subcategoria, Juros, Desconto, Motivo e Escopo de Recorrência."""
    valor_num = converter_valor_monetario(valor)
    if valor_num <= 0:
        return JSONResponse(status_code=400, content={"status": "erro", "sucesso": False, "erro": "Valor deve ser maior que zero."})

    juros_num = round(converter_valor_monetario(juros), 2) if juros is not None else 0.0
    desconto_num = round(converter_valor_monetario(desconto), 2) if desconto is not None else 0.0
    motivo_ajuste_str = (motivo_ajuste or "").strip()
    escopo_str = (escopo_edicao or "somente_esta").strip().lower()

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("PRAGMA table_info(transacoes)")
        cols_tr = [c[1] if isinstance(c, tuple) else c["name"] for c in cur.fetchall()]
        if "subcategoria" not in cols_tr:
            cur.execute("ALTER TABLE transacoes ADD COLUMN subcategoria TEXT")
            conn.commit()
        if "juros" not in cols_tr:
            cur.execute("ALTER TABLE transacoes ADD COLUMN juros REAL DEFAULT 0")
            conn.commit()
        if "desconto" not in cols_tr:
            cur.execute("ALTER TABLE transacoes ADD COLUMN desconto REAL DEFAULT 0")
            conn.commit()
        if "motivo_ajuste" not in cols_tr:
            cur.execute("ALTER TABLE transacoes ADD COLUMN motivo_ajuste TEXT")
            conn.commit()

        conta_id, conta_nome = resolver_conta_bancaria(conn, conta)

        pago_int = 1 if (pago == 1 or str(pago).strip() in ["1", "true", "True"]) else 0
        afeta_saldo = 1 if pago_int == 1 else 0
        subcat_str = (subcategoria or "").strip()

        if id and int(id) > 0:
            tid = int(id)
            cur.execute("""
                SELECT id, data, descricao, tipo, categoria, subcategoria, conta, grupo_parcelamento, status_rateio, pago
                FROM transacoes WHERE id = ?
            """, (tid,))
            tr_antiga = cur.fetchone()

            # 1. Atualiza a transação principal
            titular_salvar = (responsavel or "").strip()
            if titular_salvar:
                cur.execute("""
                    UPDATE transacoes
                    SET data = ?, descricao = ?, valor = ?, tipo = ?, categoria = ?, subcategoria = ?, conta = ?, conta_id = ?, pago = ?, afeta_saldo_bancario = ?, juros = ?, desconto = ?, motivo_ajuste = ?, titular = ?
                    WHERE id = ?
                """, (str(data)[:10], descricao.strip(), valor_num, tipo, categoria, subcat_str, conta_nome, conta_id, pago_int, afeta_saldo, juros_num, desconto_num, motivo_ajuste_str, titular_salvar, tid))
            else:
                cur.execute("""
                    UPDATE transacoes
                    SET data = ?, descricao = ?, valor = ?, tipo = ?, categoria = ?, subcategoria = ?, conta = ?, conta_id = ?, pago = ?, afeta_saldo_bancario = ?, juros = ?, desconto = ?, motivo_ajuste = ?
                    WHERE id = ?
                """, (str(data)[:10], descricao.strip(), valor_num, tipo, categoria, subcat_str, conta_nome, conta_id, pago_int, afeta_saldo, juros_num, desconto_num, motivo_ajuste_str, tid))
            
            # Sincroniza veiculo_abastecimentos caso haja vínculo
            try:
                cur.execute("""
                    UPDATE veiculo_abastecimentos
                    SET data = ?, valor_pago = ?, conta = ?, conta_id = ?
                    WHERE transacao_id = ?
                """, (str(data)[:10], valor_num, conta_nome, conta_id, tid))
            except Exception:
                pass

            qtd_afetadas_serie = 0
            if tr_antiga and escopo_str in ("esta_e_proximas", "toda_serie"):
                grp = tr_antiga["grupo_parcelamento"] or ""
                desc_ant = (tr_antiga["descricao"] or "").strip()
                dt_ant = str(tr_antiga["data"] or "")[:10]

                # Aplica apenas em ocorrências PENDENTES da série (nunca reescreve pagas/conciliadas)
                if grp:
                    if escopo_str == "esta_e_proximas":
                        cur.execute("""
                            UPDATE transacoes
                            SET valor = ?, categoria = ?, subcategoria = ?, conta = ?, conta_id = ?
                            WHERE grupo_parcelamento = ? AND data > ? AND (pago = 0 OR pago IS NULL) AND id != ?
                        """, (valor_num, categoria, subcat_str, conta_nome, conta_id, grp, dt_ant, tid))
                    else:  # toda_serie
                        cur.execute("""
                            UPDATE transacoes
                            SET valor = ?, categoria = ?, subcategoria = ?, conta = ?, conta_id = ?
                            WHERE grupo_parcelamento = ? AND (pago = 0 OR pago IS NULL) AND id != ?
                        """, (valor_num, categoria, subcat_str, conta_nome, conta_id, grp, tid))
                    qtd_afetadas_serie = cur.rowcount
                elif desc_ant:
                    if escopo_str == "esta_e_proximas":
                        cur.execute("""
                            UPDATE transacoes
                            SET valor = ?, categoria = ?, subcategoria = ?, conta = ?, conta_id = ?
                            WHERE LOWER(TRIM(descricao)) = LOWER(TRIM(?)) AND tipo = ? AND data > ? AND (pago = 0 OR pago IS NULL) AND id != ?
                        """, (valor_num, categoria, subcat_str, conta_nome, conta_id, desc_ant, tr_antiga["tipo"], dt_ant, tid))
                    else:  # toda_serie
                        cur.execute("""
                            UPDATE transacoes
                            SET valor = ?, categoria = ?, subcategoria = ?, conta = ?, conta_id = ?
                            WHERE LOWER(TRIM(descricao)) = LOWER(TRIM(?)) AND tipo = ? AND (pago = 0 OR pago IS NULL) AND id != ?
                        """, (valor_num, categoria, subcat_str, conta_nome, conta_id, desc_ant, tr_antiga["tipo"], tid))
                    qtd_afetadas_serie = cur.rowcount

            conn.commit()

            # Recalcula saldo consolidado imediatamente
            res_saldo = saldo_service.calcular_saldo_consolidado(conn)

            msg_sucesso = f"Lançamento '{descricao.strip()}' atualizado com sucesso!"
            if qtd_afetadas_serie > 0:
                msg_sucesso += f" (+ {qtd_afetadas_serie} parcelas futuras atualizadas na série)"

            return {
                "status": "sucesso",
                "sucesso": True,
                "mensagem": msg_sucesso,
                "qtd_serie_atualizada": qtd_afetadas_serie,
                "saldo_consolidado": float(res_saldo.get("saldo_consolidado", 0.0))
            }

        # Se for despesa e a conta selecionada for um cartão de crédito cadastrado
        cur.execute("SELECT id FROM cartoes WHERE id = ? OR LOWER(TRIM(nome)) = LOWER(TRIM(?))", (conta_id, conta_nome))
        row_crd_check = cur.fetchone()
        if tipo.strip().lower() == "despesa" and row_crd_check:
            cid_alvo = row_crd_check["id"] if isinstance(row_crd_check, sqlite3.Row) else row_crd_check[0]
            ok_crd, msg_crd, _ = criar_despesa_cartao(
                conn=conn,
                cartao_id=cid_alvo,
                descricao=descricao,
                valor_total=valor_num,
                data_compra=str(data)[:10],
                categoria=categoria,
                subcategoria=subcat_str,
                responsavel=responsavel,
                parcelas=int(parcelas or 1),
                fatura_destino=fatura_destino or "atual",
                juros=juros_num
            )
            if not ok_crd:
                return JSONResponse(status_code=400, content={"status": "erro", "sucesso": False, "erro": msg_crd})
            res_saldo = saldo_service.calcular_saldo_consolidado(conn)
            return {
                "status": "sucesso",
                "sucesso": True,
                "mensagem": msg_crd,
                "saldo_consolidado": float(res_saldo.get("saldo_consolidado", 0.0))
            }

        # Tratar divisão de despesa comum em 2 contas (Split)
        eh_split_lanc = str(split_pagamento).strip().lower() in ("1", "true", "on", "yes") and tipo.strip().lower() == "despesa"
        if eh_split_lanc:
            try:
                v1_lanc = converter_valor_monetario(valor_1)
            except Exception:
                v1_lanc = round(valor_num / 2.0, 2)
            try:
                v2_lanc = converter_valor_monetario(valor_2)
            except Exception:
                v2_lanc = round(valor_num - v1_lanc, 2)

            if v1_lanc <= 0 or v2_lanc <= 0:
                return JSONResponse(status_code=400, content={"status": "erro", "sucesso": False, "erro": "No pagamento dividido, os valores de ambas as contas devem ser maiores que zero."})
            if round(v1_lanc + v2_lanc, 2) != round(valor_num, 2):
                return JSONResponse(status_code=400, content={"status": "erro", "sucesso": False, "erro": f"A soma das duas contas (R$ {v1_lanc:.2f} + R$ {v2_lanc:.2f} = R$ {v1_lanc+v2_lanc:.2f}) não confere com o total da despesa (R$ {valor_num:.2f})."})

            cid_1, cnome_1 = resolver_conta_bancaria(conn, conta)
            cid_2, cnome_2 = resolver_conta_bancaria(conn, conta_2 or "Dinheiro / Carteira")

            # Cria Transação 1
            desc_1 = f"{descricao.strip()} (1/2 via {cnome_1})"
            cur.execute("""
                INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, juros, desconto, motivo_ajuste, status_rateio)
                VALUES (?, ?, ?, 'despesa', ?, ?, ?, ?, ?, ?, ?, ?, ?, 'split_1')
            """, (str(data)[:10], desc_1, v1_lanc, categoria, subcat_str, cnome_1, cid_1, pago_int, afeta_saldo, juros_num, desconto_num, motivo_ajuste_str))

            # Cria Transação 2
            desc_2 = f"{descricao.strip()} (2/2 via {cnome_2})"
            cur.execute("""
                INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, juros, desconto, motivo_ajuste, status_rateio)
                VALUES (?, ?, ?, 'despesa', ?, ?, ?, ?, ?, ?, 0, 0, ?, 'split_2')
            """, (str(data)[:10], desc_2, v2_lanc, categoria, subcat_str, cnome_2, cid_2, pago_int, afeta_saldo, motivo_ajuste_str))
            conn.commit()

            res_saldo = saldo_service.calcular_saldo_consolidado(conn)
            return {
                "status": "sucesso",
                "sucesso": True,
                "mensagem": f"Despesa '{descricao.strip()}' de {formatar_moeda_br(valor_num)} dividida com sucesso: {cnome_1} ({formatar_moeda_br(v1_lanc)}) e {cnome_2} ({formatar_moeda_br(v2_lanc)})!",
                "saldo_consolidado": float(res_saldo.get("saldo_consolidado", 0.0))
            }

        titular_ins = (responsavel or "").strip() or "Carlos"
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, juros, desconto, motivo_ajuste, titular)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (str(data)[:10], descricao.strip(), valor_num, tipo, categoria, subcat_str, conta_nome, conta_id, pago_int, afeta_saldo, juros_num, desconto_num, motivo_ajuste_str, titular_ins))
        conn.commit()

        res_saldo = saldo_service.calcular_saldo_consolidado(conn)
        return {
            "status": "sucesso",
            "sucesso": True,
            "mensagem": f"{tipo.capitalize()} '{descricao.strip()}' de {formatar_moeda_br(valor_num)} lançada com sucesso!",
            "saldo_consolidado": float(res_saldo.get("saldo_consolidado", 0.0))
        }
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"status": "erro", "sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/lancamentos/{transacao_id}/editar")
@app.put("/api/lancamentos/{transacao_id}/editar")
@app.post("/api/lancamentos/editar")
@app.post("/api/lancamentos/{transacao_id}")
@app.put("/api/lancamentos/{transacao_id}")
async def api_editar_lancamento_unificado(
    request: Request,
    transacao_id: Optional[str] = None
):
    """
    Endpoint completo para gaveta lateral de edição de lançamentos:
    - Atualização de descrição, valor, categoria/subcategoria e responsável;
    - Migração de Conta Bancária para Cartão de Crédito (desvincula da conta, faturado na fatura aberta correspondente com afeta_saldo_bancario=0);
    - Migração de Cartão de Crédito para Conta Bancária;
    - Suporte a Recorrência/Repetição fixa ou parcelamento em X vezes (mensal, quinzenal ou semanal).
    """
    content_type = request.headers.get("content-type", "")
    if "application/json" in content_type:
        try:
            data = await request.json()
        except Exception:
            data = {}
    else:
        try:
            form = await request.form()
            data = dict(form)
        except Exception:
            data = {}

    tid_raw = data.get("id") or transacao_id
    if not tid_raw or str(tid_raw).strip() in ("", "editar"):
        return JSONResponse(status_code=400, content={"sucesso": False, "status": "erro", "erro": "ID do lançamento não informado."})

    tid_str = str(tid_raw).strip()
    if not tid_str.isdigit():
        # Edição pontual de ocorrência projetada (ID virtual não numérico):
        # Cria um lançamento real só para aquele mês e marca a ocorrência na recorrência como substituída.
        import re as _re
        conn = conectar_db()
        try:
            cur = conn.cursor()
            desc_nova = str(data.get("descricao") or "Lançamento Recorrente").strip()
            val_novo = converter_valor_monetario(data.get("valor") or data.get("valor_original") or 0.0)
            dt_nova = str(data.get("data") or date.today().strftime("%Y-%m-%d"))[:10]
            cat_nova = str(data.get("categoria") or "Outros Gastos").strip()
            subcat_nova = str(data.get("subcategoria") or "").strip() or None
            tipo_novo = str(data.get("tipo") or "despesa").strip()
            conta_id_novo = int(data.get("conta_id") or 1) if str(data.get("conta_id") or "").isdigit() else 1
            conta_nome_novo = str(data.get("conta") or "Mercado Pago").strip()
            pago_novo = 1 if str(data.get("pago") or "0") in ("1", "true", "True", "pago") else 0
            st_pag = "pago" if pago_novo == 1 else "pendente"

            cur.execute("""
                INSERT INTO transacoes (
                    data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id,
                    pago, status_pagamento, afeta_saldo_bancario, origem
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, 'recorrencia_editada')
            """, (dt_nova, desc_nova, val_novo, tipo_novo, cat_nova, subcat_nova, conta_nome_novo, conta_id_novo, pago_novo, st_pag))
            novo_id = cur.lastrowid

            m_mes = _re.search(r"(\d{4}-\d{2})", tid_str)
            data_cancel = f"{m_mes.group(1)}-01" if m_mes else f"{dt_nova[:7]}-01"
            cur.execute("""
                INSERT INTO regras_recorrentes_canceladas (descricao, categoria, valor, data_cancelamento, motivo, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (desc_nova, cat_nova, val_novo, data_cancel, f"Substituída por lançamento #{novo_id} ({tid_str})", datetime.datetime.now().isoformat()))

            conn.commit()
            return {"sucesso": True, "id": novo_id, "mensagem": f"Ocorrência salva com sucesso para {dt_nova}!"}
        except Exception as e_virt:
            conn.rollback()
            return JSONResponse(status_code=500, content={"sucesso": False, "status": "erro", "erro": f"Erro ao salvar ocorrência: {e_virt}"})
        finally:
            conn.close()

    tid = int(tid_str)

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM transacoes WHERE id = ?", (tid,))
        row_antiga = cur.fetchone()
        if not row_antiga:
            return JSONResponse(status_code=404, content={"sucesso": False, "status": "erro", "erro": "Lançamento não encontrado."})
        tr_antiga = dict(row_antiga)

        descricao = str(data.get("descricao") or tr_antiga.get("descricao") or "").strip()
        if not descricao:
            return JSONResponse(status_code=400, content={"sucesso": False, "status": "erro", "erro": "Descrição é obrigatória."})

        valor_raw = data.get("valor") or data.get("valor_original") or tr_antiga.get("valor") or 0.0
        valor_num = converter_valor_monetario(valor_raw)
        if valor_num <= 0:
            return JSONResponse(status_code=400, content={"sucesso": False, "status": "erro", "erro": "O valor deve ser maior que zero."})

        data_req = str(data.get("data") or tr_antiga.get("data") or date.today().strftime("%Y-%m-%d"))[:10]
        try:
            dt_req_obj = datetime.datetime.strptime(data_req, "%Y-%m-%d").date()
        except Exception:
            dt_req_obj = date.today()

        tipo = str(data.get("tipo") or tr_antiga.get("tipo") or "despesa").strip().lower()
        categoria = str(data.get("categoria") or tr_antiga.get("categoria") or "Outros").strip()
        subcategoria = str(data.get("subcategoria") or tr_antiga.get("subcategoria") or "").strip()
        responsavel = str(data.get("responsavel") or data.get("titular") or tr_antiga.get("titular") or "Carlos").strip()
        if responsavel.lower() in ("a confirmar", "none", ""):
            responsavel = "Carlos"

        pago_raw = data.get("pago")
        pago_int = 1 if (pago_raw in (1, "1", True, "true", "on", "yes")) else 0

        juros_num = round(converter_valor_monetario(data.get("juros") or 0.0), 2)
        desconto_num = round(converter_valor_monetario(data.get("desconto") or 0.0), 2)
        motivo_ajuste = str(data.get("motivo_ajuste") or "").strip()
        escopo_edicao = str(data.get("escopo_edicao") or "somente_esta").strip().lower()

        recorrente_raw = data.get("recorrente")
        eh_recorrente = bool(recorrente_raw in (1, "1", True, "true", "on", "yes"))
        frequencia = str(data.get("frequencia") or "mensal").strip().lower()
        tipo_termino = str(data.get("tipo_termino") or "fixo").strip().lower()
        try:
            total_parc = int(data.get("total_parcelas") or 1)
        except Exception:
            total_parc = 1

        # Identificar Conta / Cartão de Destino
        conta_input = str(data.get("conta") or tr_antiga.get("conta") or "Mercado Pago").strip()
        cur.execute("SELECT id, nome, dia_fechamento, dia_vencimento, titular FROM cartoes")
        cartoes_db = cur.fetchall()
        crd_match = None
        for crd in cartoes_db:
            if (conta_input.lower().startswith("cartao_") and str(crd["id"]) == conta_input.split("_")[1]) or \
               (str(crd["id"]) == conta_input) or \
               (crd["nome"].lower().strip() == conta_input.lower().strip()) or \
               ("inter" in crd["nome"].lower() and "inter" in conta_input.lower()):
                crd_match = crd
                break

        eh_cartao = (crd_match is not None)

        if eh_cartao:
            cartao_id = int(crd_match["id"])
            cartao_nome = str(crd_match["nome"])
            dia_fech = int(crd_match["dia_fechamento"] or 1)
            dia_venc = int(crd_match["dia_vencimento"] or 7)

            # Calcula vencimento da fatura com base na data da compra informada
            ano_v, mes_v, dia_v = calcular_ciclo_fatura_cartao(dia_fech, dia_venc, dt_req_obj, fatura_destino="atual")
            dt_venc_fatura = f"{ano_v:04d}-{mes_v:02d}-{dia_v:02d}"
            ref_ext = f"data_compra:{dt_req_obj.strftime('%Y-%m-%d')}"

            # Atualiza lançamento: vincula ao cartão, desobriga conta bancária (afeta_saldo_bancario=0)
            cur.execute("""
                UPDATE transacoes
                SET data = ?,
                    descricao = ?,
                    valor = ?,
                    tipo = ?,
                    categoria = ?,
                    subcategoria = ?,
                    conta = ?,
                    conta_id = ?,
                    afeta_saldo_bancario = 0,
                    pago = 0,
                    status_pagamento = 'pendente',
                    titular = ?,
                    juros = ?,
                    desconto = ?,
                    motivo_ajuste = ?,
                    ref_externa = ?,
                    data_liquidacao = NULL
                WHERE id = ?
            """, (dt_venc_fatura, descricao, valor_num, tipo, categoria, subcategoria, cartao_nome, cartao_id, responsavel, juros_num, desconto_num, motivo_ajuste, ref_ext, tid))

        else:
            # Conta bancária regular
            conta_id, conta_nome = resolver_conta_bancaria(conn, conta_input)
            afeta_saldo = 1 if pago_int == 1 else 0
            dt_liq = dt_req_obj.strftime("%Y-%m-%d") if pago_int == 1 else None
            st_pag = "pago" if pago_int == 1 else "pendente"

            cur.execute("""
                UPDATE transacoes
                SET data = ?,
                    descricao = ?,
                    valor = ?,
                    tipo = ?,
                    categoria = ?,
                    subcategoria = ?,
                    conta = ?,
                    conta_id = ?,
                    afeta_saldo_bancario = ?,
                    pago = ?,
                    status_pagamento = ?,
                    titular = ?,
                    juros = ?,
                    desconto = ?,
                    motivo_ajuste = ?,
                    data_liquidacao = ?
                WHERE id = ?
            """, (dt_req_obj.strftime("%Y-%m-%d"), descricao, valor_num, tipo, categoria, subcategoria, conta_nome, conta_id, afeta_saldo, pago_int, st_pag, responsavel, juros_num, desconto_num, motivo_ajuste, dt_liq, tid))

        # Recorrência / Parcelamento
        if eh_recorrente:
            if tipo_termino == "parcelado" and total_parc > 1:
                grp_parc = f"parc_{tid}_{int(datetime.datetime.now().timestamp())}"
                cur.execute("""
                    UPDATE transacoes
                    SET numero_parcela = 1,
                        total_parcelas_compra = ?,
                        grupo_parcelamento = ?
                    WHERE id = ?
                """, (total_parc, grp_parc, tid))

                for i in range(2, total_parc + 1):
                    passo = i - 1
                    if frequencia == "semanal":
                        dt_parc = dt_req_obj + datetime.timedelta(weeks=passo)
                    elif frequencia == "quinzenal":
                        dt_parc = dt_req_obj + datetime.timedelta(days=14 * passo)
                    else:  # mensal
                        m_calc = dt_req_obj.month + passo
                        a_calc = dt_req_obj.year + ((m_calc - 1) // 12)
                        m_calc = ((m_calc - 1) % 12) + 1
                        d_calc = min(dt_req_obj.day, calendar.monthrange(a_calc, m_calc)[1])
                        dt_parc = datetime.date(a_calc, m_calc, d_calc)

                    if eh_cartao:
                        ano_fp, mes_fp, dia_fp = calcular_ciclo_fatura_cartao(dia_fech, dia_venc, dt_parc)
                        dt_venc_p = f"{ano_fp:04d}-{mes_fp:02d}-{dia_fp:02d}"
                        ref_ext_p = f"data_compra:{dt_parc.strftime('%Y-%m-%d')}"
                        c_nm_p = cartao_nome
                        c_id_p = cartao_id
                        afeta_p = 0
                    else:
                        dt_venc_p = dt_parc.strftime("%Y-%m-%d")
                        ref_ext_p = None
                        c_nm_p = conta_nome
                        c_id_p = conta_id
                        afeta_p = 0

                    d_desc_p = f"{descricao} ({i:02d}/{total_parc:02d})"
                    cur.execute("""
                        INSERT INTO transacoes (
                            data, descricao, valor, tipo, categoria, subcategoria,
                            conta, conta_id, pago, afeta_saldo_bancario, status_pagamento,
                            titular, numero_parcela, total_parcelas_compra, grupo_parcelamento,
                            ref_externa
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?, 'pendente', ?, ?, ?, ?, ?)
                    """, (dt_venc_p, d_desc_p, valor_num, tipo, categoria, subcategoria, c_nm_p, c_id_p, afeta_p, responsavel, i, total_parc, grp_parc, ref_ext_p))

            elif tipo_termino in ("fixo", "indeterminado") or eh_recorrente:
                slug_desc = re.sub(r'[^a-zA-Z0-9]', '_', descricao.lower())[:15]
                grp_fixa = f"fixa_{slug_desc}_{frequencia}"
                cur.execute("""
                    UPDATE transacoes
                    SET status_rateio = 'fixa_recorrente',
                        natureza_gasto = 'fixa',
                        grupo_parcelamento = ?
                    WHERE id = ?
                """, (grp_fixa, tid))

                for k in range(1, 4):
                    if frequencia == "semanal":
                        dt_fut = dt_req_obj + datetime.timedelta(weeks=k)
                    elif frequencia == "quinzenal":
                        dt_fut = dt_req_obj + datetime.timedelta(days=14 * k)
                    else:  # mensal
                        m_calc = dt_req_obj.month + k
                        a_calc = dt_req_obj.year + ((m_calc - 1) // 12)
                        m_calc = ((m_calc - 1) % 12) + 1
                        d_calc = min(dt_req_obj.day, calendar.monthrange(a_calc, m_calc)[1])
                        dt_fut = datetime.date(a_calc, m_calc, d_calc)

                    if eh_cartao:
                        ano_ff, mes_ff, dia_ff = calcular_ciclo_fatura_cartao(dia_fech, dia_venc, dt_fut)
                        dt_reg_fut = f"{ano_ff:04d}-{mes_ff:02d}-{dia_ff:02d}"
                        ref_ext_f = f"data_compra:{dt_fut.strftime('%Y-%m-%d')}"
                        c_nm_f = cartao_nome
                        c_id_f = cartao_id
                        afeta_f = 0
                    else:
                        dt_reg_fut = dt_fut.strftime("%Y-%m-%d")
                        ref_ext_f = None
                        c_nm_f = conta_nome
                        c_id_f = conta_id
                        afeta_f = 0

                    cur.execute("""
                        SELECT COUNT(*) FROM transacoes
                        WHERE LOWER(TRIM(descricao)) = LOWER(TRIM(?))
                          AND (data = ? OR ref_externa = ?)
                    """, (descricao, dt_reg_fut, ref_ext_f))
                    if cur.fetchone()[0] == 0:
                        cur.execute("""
                            INSERT INTO transacoes (
                                data, descricao, valor, tipo, categoria, subcategoria,
                                conta, conta_id, pago, afeta_saldo_bancario, status_pagamento,
                                titular, grupo_parcelamento, status_rateio, ref_externa
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, 0, ?, 'pendente', ?, ?, 'fixa_recorrente', ?)
                        """, (dt_reg_fut, descricao, valor_num, tipo, categoria, subcategoria, c_nm_f, c_id_f, afeta_f, responsavel, grp_fixa, ref_ext_f))

        # Escopo de edição em séries existentes
        if tr_antiga.get("grupo_parcelamento") and escopo_edicao in ("esta_e_proximas", "toda_serie"):
            grp_exist = tr_antiga["grupo_parcelamento"]
            dt_ant_str = str(tr_antiga["data"])[:10]
            if escopo_edicao == "esta_e_proximas":
                cur.execute("""
                    UPDATE transacoes
                    SET valor = ?, categoria = ?, subcategoria = ?, titular = ?
                    WHERE grupo_parcelamento = ? AND data > ? AND (pago = 0 OR pago IS NULL) AND id != ?
                """, (valor_num, categoria, subcategoria, responsavel, grp_exist, dt_ant_str, tid))
            else:
                cur.execute("""
                    UPDATE transacoes
                    SET valor = ?, categoria = ?, subcategoria = ?, titular = ?
                    WHERE grupo_parcelamento = ? AND (pago = 0 OR pago IS NULL) AND id != ?
                """, (valor_num, categoria, subcategoria, responsavel, grp_exist, tid))

        conn.commit()
        return JSONResponse(content={
            "sucesso": True,
            "status": "sucesso",
            "mensagem": "Lançamento atualizado com sucesso!",
            "id": tid,
            "eh_cartao": eh_cartao,
            "conta": cartao_nome if eh_cartao else conta_nome,
            "data_fatura": dt_venc_fatura if eh_cartao else dt_req_obj.strftime("%Y-%m-%d")
        })
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "status": "erro", "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/lancamentos/{transacao_id}/toggle-status")
async def api_toggle_status_lancamento(transacao_id: int):
    """
    Alterna imediatamente o status de um lançamento entre Pendente e Pago (estilo Organizze):
    - Se estava Pago (pago=1): reverte para Pendente, estornando da conta se aplicável.
    - Se estava Pendente (pago=0): confirma como Pago, debitando da conta correspondente se afetar saldo.
    Retorna imediatamente o novo saldo da conta bancária e o novo Saldo Atual Disponível consolidado.
    """
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT * FROM transacoes WHERE id = ?", (transacao_id,))
        row = cur.fetchone()
        if not row:
            return JSONResponse(status_code=404, content={"sucesso": False, "erro": "Lançamento não encontrado."})
        
        t = dict(row)
        pago_atual = int(t.get("pago") or 0)
        descricao = t.get("descricao") or "Lançamento"
        hoje_str = date.today().strftime("%Y-%m-%d")
        conta_id = t.get("conta_id")
        conta_str = str(t.get("conta") or "").strip()

        if not conta_id:
            cur.execute("SELECT id FROM contas_config WHERE nome = ? LIMIT 1", (conta_str,))
            row_c = cur.fetchone()
            conta_id = int(row_c["id"]) if row_c else 1
        else:
            conta_id = int(conta_id)
        
        if pago_atual == 1:
            try:
                saldo_service.desfazer_pagamento_transacao(conn, transacao_id, motivo="Toggle rápido para Pendente")
            except Exception:
                pass
            cur.execute("""
                UPDATE transacoes 
                SET pago = 0, status_pagamento = 'pendente', data_liquidacao = NULL, valor_pago = NULL
                WHERE id = ?
            """, (transacao_id,))
            conn.commit()
            msg = f"'{descricao}' marcado como Pendente."
            novo_pago = 0
            novo_status = "pendente"
        else:
            valor_total = float(t.get("valor") or 0.0)
            afeta = int(t.get("afeta_saldo_bancario") if t.get("afeta_saldo_bancario") is not None else 1)
            
            # Não debita se for cartão de crédito avulso
            eh_cartao = (t.get("tipo") == "cartao") or conta_str.lower().startswith("cart")
            if eh_cartao:
                afeta = 0

            try:
                if afeta == 1:
                    saldo_service.registrar_pagamento(
                        conn,
                        transacao_id=transacao_id,
                        data_pagamento=hoje_str,
                        valor_pago=valor_total,
                        conta_id=conta_id,
                        afeta_saldo_bancario=1,
                        observacao="Baixa rápida via toggle Organizze"
                    )
            except Exception:
                pass
                
            cur.execute("""
                UPDATE transacoes 
                SET pago = 1, status_pagamento = 'pago', data_liquidacao = ?, valor_pago = ?, conta_id = ?
                WHERE id = ?
            """, (hoje_str, valor_total, conta_id, transacao_id))
            conn.commit()
            msg = f"'{descricao}' confirmado como Pago!"
            novo_pago = 1
            novo_status = "pago"

        # Recalcular saldos atualizados imediatamente
        res_saldo = saldo_service.calcular_saldo_consolidado(conn)
        saldo_consolidado = float(res_saldo.get("saldo_consolidado", 0.0))

        res_conta = saldo_service.calcular_saldo_conta(conn, conta_id)
        saldo_conta = float(res_conta.get("saldo_atual", 0.0))
        conta_nome = res_conta.get("conta_nome", conta_str or "Conta")

        # Recalcular quantidade real e estrita de atrasadas
        cur.execute("""
            SELECT COUNT(*) FROM transacoes
            WHERE tipo = 'despesa' AND (pago = 0 OR pago IS NULL) AND data < ?
        """, (hoje_str,))
        qtd_atrasadas_real = int(cur.fetchone()[0] or 0)

        return JSONResponse({
            "sucesso": True,
            "pago": novo_pago,
            "novo_status": novo_status,
            "id": transacao_id,
            "conta_id": conta_id,
            "conta_nome": conta_nome,
            "novo_saldo_conta": formatar_moeda_br(saldo_conta),
            "novo_saldo_conta_valor": saldo_conta,
            "saldo_atual_disponivel": formatar_moeda_br(saldo_consolidado),
            "saldo_atual_disponivel_valor": saldo_consolidado,
            "qtd_atrasadas": qtd_atrasadas_real,
            "mensagem": msg
        })
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


# =============================================================================
# ROTAS: CONTAS & COFRINHOS
# =============================================================================

@app.get("/contas", response_class=HTMLResponse)
async def pagina_contas(request: Request):
    conn = conectar_db()
    res_saldo = saldo_service.calcular_saldo_consolidado(conn)
    saldo_livre = float(res_saldo.get("saldo_consolidado", 0.0))

    contas_lista = res_saldo.get("contas", [])
    mp_conta = next((c for c in contas_lista if "Mercado" in c["conta_nome"]), None)
    cart_conta = next((c for c in contas_lista if any(k in c["conta_nome"].lower() for k in ["dinheiro", "carteira"])), None)
    pay99_conta = next((c for c in contas_lista if any(k in c["conta_nome"].lower() for k in ["99pay", "99 pay", "saldo 99"])), None)
    mp_saldo = float(mp_conta["saldo_atual"]) if mp_conta else 40.0
    cart_saldo = float(cart_conta["saldo_atual"]) if cart_conta else 7.0
    pay99_saldo = float(pay99_conta["saldo_atual"]) if pay99_conta else 0.0

    contas_movimentacao = [
        {
            "id": c["conta_id"],
            "nome": c["conta_nome"],
            "tipo": c.get("tipo", "digital"),
            "saldo": float(c["saldo_atual"]),
            "saldo_atual": float(c["saldo_atual"]),
            "cor": c.get("cor", "#009ee3"),
            "icone": c.get("icone", "🏦"),
            "incluir_saldo_consolidado": c.get("incluir_saldo_consolidado", 1),
            "subtitulo": "Conta Principal • Pix & Débito" if "mercado" in c["conta_nome"].lower() else ("Conta Digital • Ganhos da 99" if "99" in c["conta_nome"].lower() else ("Caixa Físico • Recebimentos em Espécie" if any(k in c["conta_nome"].lower() for k in ["carteira", "dinheiro"]) else "Conta Corrente")),
            "tag": "Principal" if "mercado" in c["conta_nome"].lower() else ("Digital" if "99" in c["conta_nome"].lower() else ("Físico" if any(k in c["conta_nome"].lower() for k in ["carteira", "dinheiro"]) else "Conta"))
        }
        for c in contas_lista
        if c.get("tipo") != "cofrinho"
    ]

    cofrinhos = planejamento_service.obter_cofrinhos(conn)
    total_cofrinhos = sum(float(c.get("saldo_confirmado") or 0.0) for c in cofrinhos)
    conn.close()

    return templates.TemplateResponse(
        request=request,
        name="contas.html",
        context={
            "saldo_livre": saldo_livre,
            "mp_saldo": mp_saldo,
            "cart_saldo": cart_saldo,
            "pay99_saldo": pay99_saldo,
            "contas_movimentacao": contas_movimentacao,
            "total_reservas": total_cofrinhos,
            "saldo_total_geral": saldo_livre + total_cofrinhos,
            "cofrinhos": cofrinhos,
            "bancos_disponiveis": BANCOS_DISPONIVEIS,
            "active_tab": "contas"
        }
    )


@app.post("/contas")
@app.post("/api/contas")
@app.post("/contas/nova")
@app.post("/api/contas/nova")
@app.post("/contas/editar/{conta_id}")
@app.put("/contas/editar/{conta_id}")
@app.post("/api/contas/editar/{conta_id}")
@app.put("/api/contas/editar/{conta_id}")
@app.post("/contas/{conta_id}/editar")
@app.put("/contas/{conta_id}/editar")
@app.post("/api/contas/{conta_id}/editar")
@app.put("/api/contas/{conta_id}/editar")
@app.post("/contas/editar")
@app.post("/api/contas/editar")
@app.post("/contas/salvar")
@app.post("/api/contas/salvar")
async def api_salvar_conta(request: Request, conta_id: Optional[int] = None):
    """
    Cria ou edita uma conta em contas_config (refletida na view contas) e registra
    o ajuste/marco inicial de saldo se aplicável. Suporta JSON e formulários HTML padrão.
    """
    conn = conectar_db()
    try:
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            payload = await request.json()
            target_id = conta_id or payload.get("conta_id") or payload.get("id")
            nome = str(payload.get("nome", "")).strip()
            saldo_informado = float(payload.get("saldo") or payload.get("saldo_atual") or payload.get("saldo_inicial") or 0.0)
            cor = str(payload.get("cor", "#009ee3")).strip()
            raw_icone = str(payload.get("icone", "")).strip() or "banco_default.svg"
            icone = os.path.basename(raw_icone)
            tipo = str(payload.get("tipo", "digital")).strip()
            nao_somar = payload.get("nao_somar")
            if nao_somar is not None:
                incluir_consolidado = 0 if (nao_somar is True or nao_somar == 1 or str(nao_somar).lower() in ["true", "1", "on"]) else 1
            else:
                incluir_consolidado = int(payload.get("incluir_saldo_consolidado", 1) or 0)
        else:
            form = await request.form()
            target_id = conta_id or form.get("conta_id") or form.get("id")
            nome = str(form.get("nome", "")).strip()
            saldo_informado = float(form.get("saldo") or form.get("saldo_atual") or form.get("saldo_inicial") or 0.0)
            cor = str(form.get("cor", "#009ee3")).strip()
            raw_icone = str(form.get("icone", "")).strip() or "banco_default.svg"
            icone = os.path.basename(raw_icone)
            tipo = str(form.get("tipo", "digital")).strip()
            nao_somar = form.get("nao_somar")
            if nao_somar is not None:
                incluir_consolidado = 0 if (nao_somar is True or nao_somar == 1 or str(nao_somar).lower() in ["true", "1", "on"]) else 1
            else:
                incluir_consolidado = int(form.get("incluir_saldo_consolidado", 1) or 0)

        if not nome:
            raise HTTPException(status_code=400, detail="O nome da conta é obrigatório.")

        cur = conn.cursor()
        hoje_iso = date.today().strftime("%Y-%m-%d")

        is_ajax = ("application/json" in content_type or 
                   "application/json" in request.headers.get("accept", "") or
                   request.headers.get("x-requested-with") == "XMLHttpRequest")

        if target_id and int(target_id) > 0:
            target_id = int(target_id)
            cur.execute("""
                UPDATE contas_config 
                SET nome = ?, tipo = ?, cor = ?, icone = ?, incluir_saldo_consolidado = ?
                WHERE id = ?
            """, (nome, tipo, cor, icone, incluir_consolidado, target_id))

            # Verifica se o saldo informado difere do saldo calculado atualmente
            res_atual = saldo_service.calcular_saldo_conta(conn, target_id)
            saldo_atual = float(res_atual["saldo_atual"])
            if abs(saldo_atual - saldo_informado) > 0.009:
                diferenca = round(saldo_informado - saldo_atual, 2)
                # 1. Registra marco dinâmico de ajuste de saldo
                saldo_service.registrar_ajuste(
                    conn=conn,
                    conta_id=target_id,
                    data_ajuste=hoje_iso,
                    saldo_informado=Decimal(str(round(saldo_informado, 2))),
                    tipo="ajuste",
                    motivo="Ajuste manual de saldo via edição de conta"
                )
                # 2. Registra lançamento histórico de conferência em transacoes
                cur.execute("""
                    INSERT INTO transacoes (data, descricao, valor, tipo, categoria, conta, conta_id, pago, afeta_saldo_bancario)
                    VALUES (?, ?, ?, ?, 'AJUSTE', ?, ?, 1, 0)
                """, (
                    hoje_iso,
                    f"Ajuste de Saldo ({'+' if diferenca > 0 else ''}{diferenca:.2f})",
                    abs(diferenca),
                    "receita" if diferenca > 0 else "despesa",
                    nome,
                    target_id
                ))
            conn.commit()
            if is_ajax:
                return JSONResponse({
                    "success": True,
                    "sucesso": True,
                    "conta_id": target_id,
                    "mensagem": f"Conta '{nome}' atualizada com sucesso!"
                })
            else:
                return RedirectResponse(url="/contas", status_code=303)
        else:
            cur.execute("""
                INSERT INTO contas_config (nome, tipo, cor, icone, incluir_saldo_consolidado)
                VALUES (?, ?, ?, ?, ?)
            """, (nome, tipo, cor, icone, incluir_consolidado))
            nova_id = cur.lastrowid
            if abs(saldo_informado) > 0.009:
                saldo_service.registrar_ajuste(
                    conn=conn,
                    conta_id=nova_id,
                    data_ajuste=hoje_iso,
                    saldo_informado=Decimal(str(round(saldo_informado, 2))),
                    tipo="marco_inicial",
                    motivo="Saldo inicial de cadastro de conta"
                )
            conn.commit()
            if is_ajax:
                return JSONResponse({
                    "success": True,
                    "sucesso": True,
                    "conta_id": nova_id,
                    "mensagem": f"Conta '{nome}' cadastrada com sucesso!"
                })
            else:
                return RedirectResponse(url="/contas", status_code=303)
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()

def calcular_ciclo_fatura_cartao(dia_fechamento: int, dia_vencimento: int, data_compra: date, fatura_destino: str = "atual") -> Tuple[int, int, int]:
    """Calcula (ano, mes, dia) de vencimento da fatura com base no ciclo de fechamento.
    Exemplo Inter (fecha dia 1, vence dia 7):
    - Compras de 02/Out a 01/Nov -> Fatura de Novembro (vencimento 07/11).
    - Compras de 02/Nov a 01/Dez -> Fatura de Dezembro (vencimento 07/12).
    - Se fatura_destino == 'proxima', avança +1 mês no ciclo.
    """
    dia_c = data_compra.day
    mes_c = data_compra.month
    ano_c = data_compra.year

    if dia_c > dia_fechamento:
        mes_fech = mes_c + 1
        ano_fech = ano_c + ((mes_fech - 1) // 12)
        mes_fech = ((mes_fech - 1) % 12) + 1
    else:
        mes_fech = mes_c
        ano_fech = ano_c

    if dia_vencimento < dia_fechamento:
        mes_venc = mes_fech + 1
        ano_venc = ano_fech + ((mes_venc - 1) // 12)
        mes_venc = ((mes_venc - 1) % 12) + 1
    else:
        mes_venc = mes_fech
        ano_venc = ano_fech

    if str(fatura_destino).strip().lower() == "proxima":
        mes_venc += 1
        ano_venc += (mes_venc - 1) // 12
        mes_venc = ((mes_venc - 1) % 12) + 1

    max_d = calendar.monthrange(ano_venc, mes_venc)[1]
    dia_final = min(dia_vencimento, max_d)
    return ano_venc, mes_venc, dia_final


def criar_despesa_cartao(conn: sqlite3.Connection, cartao_id: int, descricao: str, valor_total: float, data_compra: str, categoria: str, subcategoria: Optional[str] = "", responsavel: Optional[str] = None, parcelas: int = 1, fatura_destino: str = "atual", juros: float = 0.0, creditar_receita: bool = False, conta_destino_id: Optional[int] = None, descricao_receita: Optional[str] = None, categoria_receita: Optional[str] = None) -> Tuple[bool, str, List[int]]:
    """Gera o lançamento ou série de parcelas de uma compra no cartão de crédito na tabela transacoes com suporte a juros/encargos."""
    cur = conn.cursor()
    cur.execute("SELECT id, nome, dia_fechamento, dia_vencimento, titular FROM cartoes WHERE id = ?", (cartao_id,))
    crd = cur.fetchone()
    if not crd:
        return False, "Cartão de crédito não encontrado.", []

    nome_cartao = str(crd["nome"])
    dia_fech = int(crd["dia_fechamento"] or 1)
    dia_venc = int(crd["dia_vencimento"] or 7)
    titular_cartao = responsavel or (crd["titular"] if crd["titular"] else "Carlos")

    try:
        dt_c = datetime.datetime.strptime(str(data_compra)[:10], "%Y-%m-%d").date()
    except Exception:
        dt_c = date.today()

    parcelas_int = max(1, min(24, int(parcelas or 1)))
    fatura_dest_str = str(fatura_destino or "atual").strip().lower()

    ano_base, mes_base, dia_base = calcular_ciclo_fatura_cartao(dia_fech, dia_venc, dt_c, fatura_dest_str)

    valor_base = float(valor_total)
    juros_total = max(0.0, float(juros or 0.0))
    valor_fatura_total = round(valor_base + juros_total, 2)

    val_parcela = round(valor_fatura_total / parcelas_int, 2)
    dif_val = round(valor_fatura_total - (val_parcela * parcelas_int), 2)
    val_1 = round(val_parcela + dif_val, 2)

    juros_parcela = round(juros_total / parcelas_int, 2)
    dif_juros = round(juros_total - (juros_parcela * parcelas_int), 2)
    juros_1 = round(juros_parcela + dif_juros, 2)

    grupo = f"cartao_{cartao_id}_{int(datetime.datetime.now().timestamp())}" if parcelas_int > 1 else None
    subcat_str = (subcategoria or "").strip()
    ids_gerados = []

    for i in range(1, parcelas_int + 1):
        desloc = i - 1
        m_calc = mes_base + desloc
        ano_p = ano_base + ((m_calc - 1) // 12)
        mes_p = ((m_calc - 1) % 12) + 1
        max_d = calendar.monthrange(ano_p, mes_p)[1]
        dia_p = min(dia_base, max_d)
        dt_venc = f"{ano_p:04d}-{mes_p:02d}-{dia_p:02d}"
        v_p = val_1 if i == 1 else val_parcela
        j_p = juros_1 if i == 1 else juros_parcela
        d_p = f"{descricao.strip()} ({i:02d}/{parcelas_int:02d})" if parcelas_int > 1 else descricao.strip()
        ref_ext = f"data_compra:{dt_c.strftime('%Y-%m-%d')}"

        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, titular, numero_parcela, total_parcelas_compra, grupo_parcelamento, status_pagamento, juros, ref_externa)
            VALUES (?, ?, ?, 'despesa', ?, ?, ?, ?, 0, 0, ?, ?, ?, ?, 'pendente', ?, ?)
        """, (dt_venc, d_p, v_p, categoria.strip(), subcat_str, nome_cartao, cartao_id, titular_cartao, i, parcelas_int, grupo, j_p, ref_ext))
        ids_gerados.append(cur.lastrowid)

    info_credito = ""
    if creditar_receita and conta_destino_id and valor_base > 0:
        cur.execute("SELECT id, nome FROM contas_config WHERE id = ?", (conta_destino_id,))
        row_cta = cur.fetchone()
        if row_cta:
            nome_cta_dest = str(row_cta["nome"])
            desc_rec = (descricao_receita or "").strip() or f"Empréstimo Pix Cartão - {nome_cartao}"
            cat_rec = (categoria_receita or "").strip() or "Empréstimo / Aporte"
            cur.execute("""
                INSERT INTO transacoes (
                    data, descricao, valor, tipo, categoria, conta, conta_id,
                    pago, afeta_saldo_bancario, status_pagamento, titular,
                    ref_externa, motivo_ajuste
                ) VALUES (
                    ?, ?, ?, 'receita', ?, ?, ?,
                    1, 1, 'pago', ?,
                    ?, ?
                )
            """, (
                dt_c.strftime('%Y-%m-%d'),
                desc_rec,
                round(valor_base, 2),
                cat_rec,
                nome_cta_dest,
                conta_destino_id,
                titular_cartao,
                f"operacao_casada_cartao:{cartao_id}",
                f"Crédito casado de despesa do cartão {nome_cartao}"
            ))
            id_rec = cur.lastrowid
            ids_gerados.append(id_rec)
            info_credito = f" e crédito de {formatar_moeda_br(valor_base)} lançado na conta {nome_cta_dest}"

    conn.commit()
    info_juros = f" (com {formatar_moeda_br(juros_total)} de juros/encargos)" if juros_total > 0 else ""
    return True, f"Compra '{descricao.strip()}' de {formatar_moeda_br(valor_fatura_total)}{info_juros} registrada com sucesso no cartão {nome_cartao} ({parcelas_int}x){info_credito}!", ids_gerados


@app.post("/api/cartoes/compras")
async def api_criar_compra_cartao(request: Request):
    """Endpoint dedicado para registrar compra no cartão de crédito com parcelamento e escolha de fatura."""
    conn = conectar_db()
    try:
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            data = await request.json()
        else:
            form = await request.form()
            data = dict(form)

        cartao_id_raw = data.get("cartao_id") or data.get("conta_id") or data.get("conta")
        if isinstance(cartao_id_raw, str) and cartao_id_raw.lower().startswith("cartao_"):
            cartao_id = int(cartao_id_raw.split("_")[1])
        else:
            cartao_id = int(cartao_id_raw or 0)

        if not cartao_id:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Selecione o cartão de crédito."})

        descricao = str(data.get("descricao") or "").strip()
        if not descricao:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Informe a descrição da compra."})

        valor_raw = data.get("valor") or data.get("valor_total") or 0
        valor_num = converter_valor_monetario(valor_raw)
        if valor_num <= 0:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "O valor da compra deve ser maior que zero."})

        data_compra = str(data.get("data") or data.get("data_compra") or date.today().strftime("%Y-%m-%d"))[:10]
        categoria = str(data.get("categoria") or "Cartão").strip()
        subcategoria = str(data.get("subcategoria") or "").strip()
        responsavel = str(data.get("responsavel") or data.get("titular") or "").strip() or None
        parcelas = int(data.get("parcelas") or 1)
        fatura_destino = str(data.get("fatura_destino") or "atual").strip().lower()
        
        total_fatura_raw = data.get("total_fatura") or data.get("total") or 0.0
        total_fatura_num = round(converter_valor_monetario(total_fatura_raw), 2)
        juros_raw = data.get("juros") or data.get("encargos") or 0.0
        juros_num = round(converter_valor_monetario(juros_raw), 2)

        if total_fatura_num > valor_num and juros_num <= 0:
            juros_num = round(total_fatura_num - valor_num, 2)
        elif juros_num > 0 and total_fatura_num <= 0:
            total_fatura_num = round(valor_num + juros_num, 2)

        creditar_receita_raw = data.get("creditar_receita")
        creditar_receita = bool(creditar_receita_raw is True or str(creditar_receita_raw).lower() in ("true", "1", "on", "yes"))
        conta_dest_id_raw = data.get("conta_destino_id") or data.get("conta_destino")
        conta_destino_id = int(conta_dest_id_raw) if (conta_dest_id_raw and str(conta_dest_id_raw).isdigit() and int(conta_dest_id_raw) > 0) else None
        descricao_receita = str(data.get("descricao_receita") or "").strip()
        categoria_receita = str(data.get("categoria_receita") or "Empréstimo / Aporte").strip()

        ok, msg, ids = criar_despesa_cartao(
            conn=conn,
            cartao_id=cartao_id,
            descricao=descricao,
            valor_total=valor_num,
            data_compra=data_compra,
            categoria=categoria,
            subcategoria=subcategoria,
            responsavel=responsavel,
            parcelas=parcelas,
            fatura_destino=fatura_destino,
            juros=juros_num,
            creditar_receita=creditar_receita,
            conta_destino_id=conta_destino_id,
            descricao_receita=descricao_receita,
            categoria_receita=categoria_receita
        )

        if not ok:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": msg})

        return JSONResponse({
            "status": "sucesso",
            "sucesso": True,
            "success": True,
            "mensagem": msg,
            "cartao_id": cartao_id,
            "transacoes_ids": ids
        })
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()




@app.post("/api/cartoes/faturas/pagar")
async def api_pagar_fatura_cartao(request: Request):
    """
    Liquida a fatura do cartão:
    1. Marca todas as compras da fatura do cartão como 'pago' (pago=1, status_pagamento='PAGA', data_liquidacao=data_pagamento).
       afeta_saldo_bancario permanece 0 nas compras do cartão para que não haja débito avulso duplicado.
    2. Cria uma transação real de saída/despesa com categoria 'Pagamento de fatura',
       vinculada à Conta de Origem selecionada (ex: Mercado Pago, conta_id=1) no valor exato apurado da fatura.
       Essa despesa possui pago=1, afeta_saldo_bancario=1, debitando imediatamente o saldo bancário da conta.
    3. Registra ref_externa = f"fatura_cartao:{cartao_id}:{mes_ano}" para rastreabilidade e estorno perfeito.
    """
    conn = conectar_db()
    try:
        data = await request.json()
        cartao_id = int(data.get("cartao_id") or 0)
        mes_ano = str(data.get("mes_ano") or "")[:7]
        conta_origem_id = int(data.get("conta_id") or data.get("conta_origem_id") or 1)
        data_pagamento = str(data.get("data_pagamento") or date.today().strftime("%Y-%m-%d"))[:10]
        transacao_ids = data.get("transacao_ids", [])
        valor_total_req = data.get("valor_total")

        if not cartao_id:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "ID do cartão obrigatório."})
        if not mes_ano:
            mes_ano = data_pagamento[:7]

        cur = conn.cursor()

        # Obter dados do cartão
        cur.execute("SELECT id, nome FROM cartoes WHERE id = ?", (cartao_id,))
        crd_row = cur.fetchone()
        nome_cartao = crd_row["nome"] if crd_row else f"Cartão {cartao_id}"

        # Obter dados da conta de origem
        cur.execute("SELECT id, nome FROM contas_config WHERE id = ?", (conta_origem_id,))
        cta_row = cur.fetchone()
        if not cta_row:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Conta de origem não encontrada."})
        nome_conta_origem = cta_row["nome"]

        # Identificar todas as compras da fatura
        compras_ids = []
        if transacao_ids and len(transacao_ids) > 0:
            placeholders = ",".join("?" * len(transacao_ids))
            cur.execute(f"SELECT id, valor FROM transacoes WHERE id IN ({placeholders})", tuple(transacao_ids))
            rows_compras = cur.fetchall()
            compras_ids = [r["id"] for r in rows_compras]
            total_fatura = sum(float(r["valor"] or 0.0) for r in rows_compras)
        else:
            if "inter" in nome_cartao.lower() or "aparecida" in nome_cartao.lower():
                cur.execute("""
                    SELECT id, valor FROM transacoes
                    WHERE tipo = 'despesa'
                      AND strftime('%Y-%m', data) = ?
                      AND (conta = ? OR conta_id = ? OR conta = 'Cartão Inter Aparecida' OR descricao LIKE '%Inter Aparecida%')
                      AND COALESCE(categoria, '') != 'Pagamento de fatura'
                      AND descricao NOT LIKE 'Pagamento de fatura%'
                      AND (grupo_parcelamento IS NULL OR grupo_parcelamento NOT LIKE 'pagaleve%')
                """, (mes_ano, nome_cartao, cartao_id))
            else:
                cur.execute("""
                    SELECT id, valor FROM transacoes
                    WHERE tipo = 'despesa'
                      AND strftime('%Y-%m', data) = ?
                      AND (conta = ? OR conta_id = ?)
                      AND COALESCE(categoria, '') != 'Pagamento de fatura'
                      AND descricao NOT LIKE 'Pagamento de fatura%'
                      AND (grupo_parcelamento IS NULL OR grupo_parcelamento NOT LIKE 'pagaleve%')
                """, (mes_ano, nome_cartao, cartao_id))
            rows_compras = cur.fetchall()
            compras_ids = [r["id"] for r in rows_compras]
            total_fatura = sum(float(r["valor"] or 0.0) for r in rows_compras)

        if valor_total_req is not None and float(valor_total_req) > 0:
            total_fatura = round(float(valor_total_req), 2)
        else:
            total_fatura = round(total_fatura, 2)

        # 1. Marcar compras como pagas (afeta_saldo_bancario=0 nas compras do cartão)
        if compras_ids:
            p_holders = ",".join("?" * len(compras_ids))
            cur.execute(f"""
                UPDATE transacoes
                SET pago = 1, status_pagamento = 'PAGA', data_liquidacao = ?, valor_pago = valor, afeta_saldo_bancario = 0
                WHERE id IN ({p_holders})
            """, (data_pagamento, *compras_ids))

        # 2. Idempotência: remover lançamento anterior de pagamento desta mesma fatura se houver
        ref_fatura = f"fatura_cartao:{cartao_id}:{mes_ano}"
        cur.execute("""
            DELETE FROM transacoes
            WHERE (ref_externa = ? OR ref_externa LIKE ?)
               OR (LOWER(categoria) = 'pagamento de fatura' AND conta_id = ? AND strftime('%Y-%m', data) = ? AND descricao LIKE ?)
        """, (ref_fatura, f"%{ref_fatura}%", conta_origem_id, mes_ano, f"%{nome_cartao}%"))

        # 3. Criar a transação real de saída na Conta de Origem
        if total_fatura > 0:
            cur.execute("""
                INSERT INTO transacoes
                (data, descricao, valor, tipo, categoria, conta, conta_id, pago, afeta_saldo_bancario, status_pagamento, data_liquidacao, ref_externa)
                VALUES (?, ?, ?, 'despesa', 'Pagamento de fatura', ?, ?, 1, 1, 'PAGA', ?, ?)
            """, (
                data_pagamento,
                f"Pagamento de fatura {nome_cartao}",
                total_fatura,
                nome_conta_origem,
                conta_origem_id,
                data_pagamento,
                ref_fatura
            ))

        conn.commit()
        return JSONResponse({
            "sucesso": True,
            "mensagem": f"Fatura de {nome_cartao} paga com sucesso! R$ {total_fatura:.2f} debitados de {nome_conta_origem}.",
            "total_pago": total_fatura,
            "conta_debito": nome_conta_origem,
            "itens_baixados": len(compras_ids)
        })
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/cartoes/faturas/desfazer")
async def api_desfazer_fatura_cartao(request: Request):
    """Reabre uma fatura de cartão quitada, estornando a liquidação de suas compras e devolvendo o saldo debitado à conta de pagamento."""
    conn = conectar_db()
    try:
        data = await request.json()
        transacao_ids = data.get("transacao_ids", [])
        cartao_id = data.get("cartao_id")
        mes_ano = str(data.get("mes_ano") or "")[:7]  # ex: '2026-11'

        cur = conn.cursor()

        # Obter nome do cartão se possível
        nome_cartao = ""
        if cartao_id:
            cur.execute("SELECT nome FROM cartoes WHERE id = ?", (cartao_id,))
            r_c = cur.fetchone()
            if r_c:
                nome_cartao = r_c["nome"]

        # 1. Reabrir as compras da fatura (pago = 0)
        if transacao_ids:
            placeholders = ",".join("?" * len(transacao_ids))
            cur.execute(f"""
                UPDATE transacoes
                SET pago = 0, status_pagamento = 'pendente', data_liquidacao = NULL, valor_pago = NULL, afeta_saldo_bancario = 0
                WHERE id IN ({placeholders})
            """, tuple(transacao_ids))

        if cartao_id and mes_ano:
            if "inter" in nome_cartao.lower() or "aparecida" in nome_cartao.lower():
                cur.execute("""
                    UPDATE transacoes
                    SET pago = 0, status_pagamento = 'pendente', data_liquidacao = NULL, valor_pago = NULL, afeta_saldo_bancario = 0
                    WHERE tipo = 'despesa'
                      AND strftime('%Y-%m', data) = ?
                      AND (conta = ? OR conta_id = ? OR conta = 'Cartão Inter Aparecida' OR descricao LIKE '%Inter Aparecida%')
                      AND COALESCE(categoria, '') != 'Pagamento de fatura'
                      AND descricao NOT LIKE 'Pagamento de fatura%'
                      AND (grupo_parcelamento IS NULL OR grupo_parcelamento NOT LIKE 'pagaleve%')
                """, (mes_ano, nome_cartao, cartao_id))
            else:
                cur.execute("""
                    UPDATE transacoes
                    SET pago = 0, status_pagamento = 'pendente', data_liquidacao = NULL, valor_pago = NULL, afeta_saldo_bancario = 0
                    WHERE tipo = 'despesa'
                      AND strftime('%Y-%m', data) = ?
                      AND (conta = ? OR conta_id = ?)
                      AND COALESCE(categoria, '') != 'Pagamento de fatura'
                      AND descricao NOT LIKE 'Pagamento de fatura%'
                      AND (grupo_parcelamento IS NULL OR grupo_parcelamento NOT LIKE 'pagaleve%')
                """, (mes_ano, nome_cartao, cartao_id))

        # Cancelar pagamentos em pagamentos_despesas se houver
        if transacao_ids:
            placeholders = ",".join("?" * len(transacao_ids))
            cur.execute(f"""
                UPDATE pagamentos_despesas
                SET cancelado = 1, cancelado_em = datetime('now', 'localtime'), motivo_cancelamento = 'Reabertura de Fatura'
                WHERE transacao_id IN ({placeholders}) AND cancelado = 0
            """, tuple(transacao_ids))

        # 2. Excluir a transação de débito consolidado de fatura na conta financeira para estornar o saldo bancário
        ref_fatura = f"fatura_cartao:{cartao_id}:{mes_ano}" if cartao_id and mes_ano else None
        if ref_fatura:
            cur.execute("""
                DELETE FROM transacoes
                WHERE (ref_externa = ? OR ref_externa LIKE ?)
                   OR (LOWER(categoria) = 'pagamento de fatura' AND strftime('%Y-%m', data) = ? AND (descricao LIKE ? OR ref_externa LIKE ?))
            """, (ref_fatura, f"%{ref_fatura}%", mes_ano, f"%{nome_cartao}%" if nome_cartao else "%", f"%{cartao_id}%"))
        elif mes_ano:
            cur.execute("""
                DELETE FROM transacoes
                WHERE (LOWER(categoria) = 'pagamento de fatura' OR descricao LIKE 'Pagamento de fatura%')
                  AND strftime('%Y-%m', data) = ?
            """, (mes_ano,))

        conn.commit()
        return JSONResponse({"sucesso": True, "mensagem": "Fatura reaberta com sucesso e saldo estornado para a conta de pagamento!"})
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.get("/api/cartoes/compras/{compra_id}")
@app.get("/api/transacoes/{compra_id}")
async def api_cartoes_compra_obter(compra_id: int):
    """Retorna os dados detalhados de uma compra para preencher o drawer de edição."""
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT id, descricao, valor, data, categoria, subcategoria,
                   titular, conta, juros, grupo_parcelamento,
                   numero_parcela, total_parcelas_compra, pago, ref_externa
            FROM transacoes
            WHERE id = ?
        """, (compra_id,))
        row = cur.fetchone()
        if not row:
            return JSONResponse(status_code=404, content={"sucesso": False, "erro": "Compra não encontrada."})

        valor_total = float(row["valor"] or 0.0)
        juros = float(row["juros"] or 0.0)
        valor_base = round(valor_total - juros, 2) if (juros > 0 and valor_total > juros) else valor_total

        ref_ext = str(row["ref_externa"] or "")
        dt_venc = str(row["data"] or "")[:10]
        dt_compra = dt_venc
        if "data_compra:" in ref_ext:
            try:
                dt_compra = ref_ext.split("data_compra:")[1].strip().split()[0][:10]
            except Exception:
                dt_compra = dt_venc

        data_item = {
            "id": row["id"],
            "descricao": row["descricao"],
            "descricao_limpa": row["descricao"],
            "valor": valor_base,
            "valor_base": valor_base,
            "juros": juros,
            "total_fatura": round(valor_base + juros, 2),
            "data": dt_venc,
            "data_vencimento": dt_venc,
            "data_compra": dt_compra,
            "categoria": row["categoria"] or "",
            "subcategoria": row["subcategoria"] or "",
            "responsavel": row["titular"] or "Carlos",
            "titular": row["titular"] or "Carlos",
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
@app.post("/api/cartoes/compras/{compra_id}/editar")
async def api_cartoes_compra_editar(request: Request, compra_id: Optional[int] = None):
    """Edita uma compra da fatura do cartão."""
    conn = conectar_db()
    try:
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            data = await request.json()
        else:
            form = await request.form()
            data = dict(form)

        cid = compra_id or data.get("id") or data.get("compra_id")
        if not cid:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "ID da compra não informado."})
        cid = int(cid)

        cur = conn.cursor()
        cur.execute("SELECT id, descricao, valor, grupo_parcelamento, numero_parcela, total_parcelas_compra FROM transacoes WHERE id = ?", (cid,))
        row = cur.fetchone()
        if not row:
            return JSONResponse(status_code=404, content={"sucesso": False, "erro": "Compra não encontrada."})

        nova_desc = str(data.get("descricao") or "").strip()
        if not nova_desc:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Descrição obrigatória."})

        valor_base_raw = str(data.get("valor_base") or data.get("valor") or "0").strip()
        valor_base = round(converter_valor_monetario(valor_base_raw), 2)

        juros_raw = str(data.get("juros") or "0").strip()
        juros_num = round(converter_valor_monetario(juros_raw), 2)

        total_fatura_raw = data.get("total_fatura") or data.get("valor_total")
        if total_fatura_raw is not None and str(total_fatura_raw).strip() != "":
            total_fatura_num = round(converter_valor_monetario(total_fatura_raw), 2)
        else:
            total_fatura_num = round(valor_base + juros_num, 2)

        if total_fatura_num > valor_base and juros_num <= 0:
            juros_num = round(total_fatura_num - valor_base, 2)
        elif juros_num > 0 and (total_fatura_num <= valor_base):
            total_fatura_num = round(valor_base + juros_num, 2)

        novo_valor = total_fatura_num
        novo_juros = juros_num

        nova_cat = str(data.get("categoria") or "Cartão").strip()
        nova_subcat = str(data.get("subcategoria") or "").strip()
        nova_data_venc = str(data.get("data") or data.get("vencimento") or "").strip()[:10]
        nova_data_compra = str(data.get("data_compra") or "").strip()[:10]
        novo_titular = str(data.get("titular") or data.get("responsavel") or "Carlos").strip()

        num_p = row["numero_parcela"]
        tot_p = row["total_parcelas_compra"]
        if tot_p and tot_p > 1 and num_p:
            desc_sem_sufixo = limpar_descricao_parcela(nova_desc)
            desc_final = f"{desc_sem_sufixo} - Parcela {num_p}/{tot_p}"
        else:
            desc_final = nova_desc

        ref_externa_final = f"data_compra:{nova_data_compra}" if nova_data_compra else None

        if nova_data_venc and ref_externa_final:
            cur.execute("""
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, subcategoria = ?, data = ?, titular = ?, juros = ?, ref_externa = ?
                WHERE id = ?
            """, (desc_final, novo_valor, nova_cat, nova_subcat, nova_data_venc, novo_titular, novo_juros, ref_externa_final, cid))
        elif nova_data_venc:
            cur.execute("""
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, subcategoria = ?, data = ?, titular = ?, juros = ?
                WHERE id = ?
            """, (desc_final, novo_valor, nova_cat, nova_subcat, nova_data_venc, novo_titular, novo_juros, cid))
        elif ref_externa_final:
            cur.execute("""
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, subcategoria = ?, titular = ?, juros = ?, ref_externa = ?
                WHERE id = ?
            """, (desc_final, novo_valor, nova_cat, nova_subcat, novo_titular, novo_juros, ref_externa_final, cid))
        else:
            cur.execute("""
                UPDATE transacoes
                SET descricao = ?, valor = ?, categoria = ?, subcategoria = ?, titular = ?, juros = ?
                WHERE id = ?
            """, (desc_final, novo_valor, nova_cat, nova_subcat, novo_titular, novo_juros, cid))

        # Suporte a crédito casado de receita em conta (operação casada de Pix / Empréstimo no cartão)
        creditar_receita = str(data.get("creditar_receita") or "").lower() in ("1", "true", "s", "sim", "on")
        conta_destino_id = int(data.get("conta_destino_id") or 0)
        categoria_receita = str(data.get("categoria_receita") or "Empréstimos").strip()
        descricao_receita = str(data.get("descricao_receita") or f"Receita - {desc_final}").strip()

        if creditar_receita and conta_destino_id > 0 and valor_base > 0:
            ref_receita = f"credito_casado_cartao:{cid}"
            cur.execute("SELECT id FROM transacoes WHERE ref_externa = ? AND tipo = 'receita'", (ref_receita,))
            rec_existente = cur.fetchone()

            cur.execute("SELECT nome FROM contas_config WHERE id = ?", (conta_destino_id,))
            row_cta = cur.fetchone()
            nome_cta = row_cta["nome"] if row_cta else "Conta Geral"

            dt_receita = nova_data_compra if nova_data_compra else (nova_data_venc if nova_data_venc else date.today().strftime("%Y-%m-%d"))

            if rec_existente:
                cur.execute("""
                    UPDATE transacoes
                    SET valor = ?, conta_id = ?, conta = ?, categoria = ?, descricao = ?, data = ?, titular = ?
                    WHERE id = ?
                """, (valor_base, conta_destino_id, nome_cta, categoria_receita, descricao_receita, dt_receita, novo_titular, rec_existente["id"]))
            else:
                cur.execute("""
                    INSERT INTO transacoes (tipo, valor, descricao, categoria, conta_id, conta, pago, data, titular, ref_externa)
                    VALUES ('receita', ?, ?, ?, ?, ?, 1, ?, ?, ?)
                """, (valor_base, descricao_receita, categoria_receita, conta_destino_id, nome_cta, dt_receita, novo_titular, ref_receita))

        conn.commit()
        return JSONResponse({"sucesso": True, "mensagem": "Compra atualizada com sucesso!"})
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/cartoes/compras/excluir")
@app.post("/api/cartoes/compras/{compra_id}/excluir")
async def api_cartoes_compra_excluir(request: Request, compra_id: Optional[int] = None):
    """Exclui uma compra da fatura do cartão."""
    conn = conectar_db()
    try:
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            data = await request.json()
        else:
            form = await request.form()
            data = dict(form)

        cid = compra_id or data.get("id") or data.get("compra_id")
        if not cid:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "ID da compra não informado."})
        cid = int(cid)
        excluir_futuras = str(data.get("excluir_futuras", "")).lower() in ("true", "1", "s", "sim")

        cur = conn.cursor()
        cur.execute("SELECT id, descricao, grupo_parcelamento, numero_parcela, total_parcelas_compra FROM transacoes WHERE id = ?", (cid,))
        row = cur.fetchone()
        if not row:
            return JSONResponse(status_code=404, content={"sucesso": False, "erro": "Compra não encontrada."})

        grupo = row["grupo_parcelamento"]
        num_p = row["numero_parcela"]
        tot_p = row["total_parcelas_compra"]

        if excluir_futuras and grupo and tot_p and tot_p > 1:
            cur.execute("DELETE FROM transacoes WHERE grupo_parcelamento = ? AND numero_parcela >= ?", (grupo, num_p or 1))
        else:
            cur.execute("DELETE FROM transacoes WHERE id = ?", (cid,))

        conn.commit()
        return JSONResponse({"sucesso": True, "mensagem": "Compra excluída com sucesso!"})
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/contas/{conta_id}/excluir")
@app.post("/contas/{conta_id}/excluir")
@app.post("/api/contas/excluir")
@app.post("/contas/excluir")
@app.post("/api/contas/remover")
@app.post("/contas/remover")
async def api_remover_conta(request: Request, conta_id: Optional[int] = None):
    """
    Exclui ou oculta conta de movimentação com segurança.
    """
    conn = conectar_db()
    try:
        target_id = conta_id
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            payload = await request.json()
            target_id = target_id or int(payload.get("id") or payload.get("conta_id") or 0)
        else:
            form = await request.form()
            target_id = target_id or int(form.get("id") or form.get("conta_id") or 0)

        if not target_id:
            # Se for exclusão de transação/conta a pagar enviada para /contas/excluir
            tem_transacao = False
            if "application/json" in content_type and payload.get("transacao_id"):
                tem_transacao = True
            elif "form" in content_type and form.get("transacao_id"):
                tem_transacao = True
            if tem_transacao:
                conn.close()
                return await api_excluir_conta(request)
            raise HTTPException(status_code=400, detail="ID da conta não informado.")

        conta_id = int(target_id)

        cur = conn.cursor()
        cur.execute("""
            SELECT COUNT(*) FROM transacoes 
            WHERE conta_id = ? OR conta_destino_id = ?
        """, (conta_id, conta_id))
        qtd_transacoes = cur.fetchone()[0]

        if qtd_transacoes > 0:
            cur.execute("UPDATE contas_config SET incluir_saldo_consolidado = 0 WHERE id = ?", (conta_id,))
            conn.commit()
            return JSONResponse({
                "sucesso": True,
                "mensagem": "A conta possui transações vinculadas e foi desativada do saldo consolidado."
            })
        else:
            cur.execute("DELETE FROM ajustes_saldo WHERE conta_id = ?", (conta_id,))
            cur.execute("DELETE FROM contas_config WHERE id = ?", (conta_id,))
            conn.commit()
            return JSONResponse({
                "sucesso": True,
                "mensagem": "Conta removida com sucesso!"
            })
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/cofrinhos/guardar")
async def api_cofrinho_guardar(
    cofrinho_id: int = Form(...),
    valor: float = Form(...),
    descricao: Optional[str] = Form(None)
):
    """Guarda valor do Mercado Pago em um cofrinho via saldo_service."""
    if valor <= 0:
        raise HTTPException(status_code=400, detail="Valor deve ser maior que zero.")
    conn = conectar_db()
    try:
        hoje_iso = date.today().strftime("%Y-%m-%d")
        ok, msg = saldo_service.transferir_para_cofrinho(
            conn=conn,
            cofrinho_id=cofrinho_id,
            valor=valor,
            data_iso=hoje_iso,
            descricao=descricao
        )
        if ok:
            return {"sucesso": True, "mensagem": msg}
        else:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": msg})
    finally:
        conn.close()


@app.post("/api/cofrinhos/{cofrinho_id}/editar-saldo")
async def api_cofrinho_editar_saldo(cofrinho_id: int, request: Request):
    """Permite editar manualmente o saldo/rendimento acumulado de um cofrinho."""
    try:
        body = await request.json()
        novo_saldo = converter_valor_monetario(body.get("saldo"), default=None)
    except Exception:
        novo_saldo = None
    if novo_saldo is None or novo_saldo < 0:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Informe um saldo válido."})
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE cofrinhos SET saldo_confirmado = ? WHERE id = ?", (round(float(novo_saldo), 2), cofrinho_id))
        conn.commit()
        return {"sucesso": True, "cofrinho_id": cofrinho_id, "saldo_confirmado": round(float(novo_saldo), 2)}
    finally:
        conn.close()


@app.post("/api/cofrinhos/resgatar")
async def api_cofrinho_resgatar(
    cofrinho_id: int = Form(...),
    valor: float = Form(...),
    descricao: Optional[str] = Form(None)
):
    """Resgata valor de um cofrinho para o Mercado Pago via saldo_service."""
    if valor <= 0:
        raise HTTPException(status_code=400, detail="Valor deve ser maior que zero.")
    conn = conectar_db()
    try:
        hoje_iso = date.today().strftime("%Y-%m-%d")
        ok, msg = saldo_service.retirar_de_cofrinho(
            conn=conn,
            cofrinho_id=cofrinho_id,
            valor=valor,
            data_iso=hoje_iso,
            descricao=descricao
        )
        if ok:
            return {"sucesso": True, "mensagem": msg}
        else:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": msg})
    finally:
        conn.close()


@app.post("/api/cofrinhos/{cofrinho_id}/editar-saldo")
async def api_cofrinho_editar_saldo(cofrinho_id: int, request: Request):
    """Permite editar manualmente o saldo/rendimento acumulado de um cofrinho."""
    try:
        body = await request.json()
        novo_saldo = converter_valor_monetario(body.get("saldo"), default=None)
    except Exception:
        novo_saldo = None
    if novo_saldo is None or novo_saldo < 0:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Informe um saldo válido."})
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE cofrinhos SET saldo_confirmado = ? WHERE id = ?", (round(float(novo_saldo), 2), cofrinho_id))
        conn.commit()
        return {"sucesso": True, "cofrinho_id": cofrinho_id, "saldo_confirmado": round(float(novo_saldo), 2)}
    finally:
        conn.close()


# =============================================================================
# ROTAS: CARTÕES & FATURAS
# =============================================================================

def garantir_schema_cartoes(conn: sqlite3.Connection) -> None:
    """Garante colunas estendidas na tabela cartoes e remove cartões fictícios."""
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS cartoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            bandeira TEXT DEFAULT 'Mastercard',
            limite_total REAL NOT NULL DEFAULT 0.0,
            dia_fechamento INTEGER DEFAULT 1,
            dia_vencimento INTEGER DEFAULT 7,
            cor TEXT DEFAULT '#ea580c',
            ultimos_digitos TEXT DEFAULT '0000',
            titular TEXT DEFAULT 'Carlos'
        )
    """)
    cols = [r[1] for r in cur.execute("PRAGMA table_info(cartoes)").fetchall()]
    if "ultimos_digitos" not in cols:
        cur.execute("ALTER TABLE cartoes ADD COLUMN ultimos_digitos TEXT DEFAULT '0000'")
    if "titular" not in cols:
        cur.execute("ALTER TABLE cartoes ADD COLUMN titular TEXT DEFAULT 'Carlos'")
    if "icone" not in cols:
        cur.execute("ALTER TABLE cartoes ADD COLUMN icone TEXT DEFAULT ''")
    # Garante exclusão do cartão fictício Mercado Pago Card
    cur.execute("DELETE FROM cartoes WHERE nome = 'Mercado Pago Card'")
    conn.commit()


def limpar_descricao_parcela(descricao: str) -> str:
    """Remove sufixos redundantes de parcela na descrição, ex: 'Lava e Seca - Parcela 4/10' -> 'Lava e Seca'."""
    if not descricao:
        return ""
    limpa = re.sub(r'\s*[-–—]\s*(?:Parcela\s*)?\d+\s*/\s*\d+\s*$', '', descricao, flags=re.IGNORECASE)
    limpa = re.sub(r'\s*\((?:Parcela\s*)?\d+\s*/\s*\d+\)\s*$', '', limpa, flags=re.IGNORECASE)
    limpa = re.sub(r'\s+Parcela\s+\d+\s*/\s*\d+\s*$', '', limpa, flags=re.IGNORECASE)
    return limpa.strip() or descricao


def materializar_parcelas_futuras_cartao(conn: sqlite3.Connection) -> None:
    """Garante de forma idempotente que compras parceladas no cartão de crédito
    tenham todas as suas parcelas futuras registradas na tabela transacoes."""
    cur = conn.cursor()
    cur.execute("SELECT id, nome FROM cartoes")
    rows_crd = cur.fetchall()
    nomes_cartoes = set()
    mapa_ids = {}
    for r in rows_crd:
        nomes_cartoes.add(r["nome"].lower())
        nomes_cartoes.add(f"cartão {r['nome']}".lower())
        nomes_cartoes.add(f"cartao {r['nome']}".lower())
        mapa_ids[r["nome"].lower()] = r["id"]

    cur.execute("""
        SELECT id, data, descricao, valor, categoria, conta, conta_id, titular,
               grupo_parcelamento, numero_parcela, total_parcelas_compra, subcategoria
        FROM transacoes
        WHERE tipo = 'despesa'
          AND total_parcelas_compra > 1
          AND COALESCE(categoria, '') != 'Pagamento de fatura'
          AND descricao NOT LIKE 'Pagamento de fatura%'
          AND (grupo_parcelamento IS NULL OR grupo_parcelamento NOT LIKE 'pagaleve%')
    """)
    compras = cur.fetchall()

    for row in compras:
        c_nome = (row["conta"] or "").lower()
        is_cartao = False
        cid = row["conta_id"]
        for nc in nomes_cartoes:
            if nc in c_nome:
                is_cartao = True
                if not cid:
                    cid = mapa_ids.get(nc)
                break
        if "cartão" in c_nome or "cartao" in c_nome or (row["conta"] and "inter" in row["conta"].lower()):
            is_cartao = True

        if not is_cartao:
            continue

        tot_p = row["total_parcelas_compra"] or 1
        num_p = row["numero_parcela"] or 1
        desc_base = limpar_descricao_parcela(row["descricao"])
        grupo = row["grupo_parcelamento"]
        dt_base_str = str(row["data"])[:10]

        try:
            dt_base = datetime.datetime.strptime(dt_base_str, "%Y-%m-%d").date()
        except Exception:
            continue

        for p in range(num_p + 1, tot_p + 1):
            offset_meses = p - num_p
            y = dt_base.year + ((dt_base.month - 1 + offset_meses) // 12)
            m = ((dt_base.month - 1 + offset_meses) % 12) + 1
            max_d = calendar.monthrange(y, m)[1]
            d = min(dt_base.day, max_d)
            dt_parc = f"{y:04d}-{m:02d}-{d:02d}"

            cur.execute("""
                SELECT id FROM transacoes
                WHERE tipo = 'despesa'
                  AND total_parcelas_compra = ?
                  AND numero_parcela = ?
                  AND (
                    (grupo_parcelamento IS NOT NULL AND grupo_parcelamento = ?)
                    OR (descricao LIKE ? AND strftime('%Y-%m', data) = ?)
                  )
            """, (tot_p, p, grupo if grupo else f"__none__", f"{desc_base}%", f"{y:04d}-{m:02d}"))
            ja_existe = cur.fetchone()

            if not ja_existe:
                desc_futura = f"{desc_base} - Parcela {p}/{tot_p}"
                cur.execute("""
                    INSERT INTO transacoes (
                        data, descricao, valor, categoria, conta, conta_id, tipo,
                        pago, grupo_parcelamento, numero_parcela, total_parcelas_compra,
                        titular, subcategoria
                    ) VALUES (?, ?, ?, ?, ?, ?, 'despesa', 0, ?, ?, ?, ?, ?)
                """, (
                    dt_parc, desc_futura, row["valor"], row["categoria"], row["conta"], cid,
                    grupo or f"cartao_{row['id']}", p, tot_p, row["titular"], row["subcategoria"]
                ))
    conn.commit()

@app.get("/cartoes", response_class=HTMLResponse)
async def pagina_cartoes(
    request: Request,
    c: Optional[str] = Query(None),
    mes: Optional[int] = Query(None),
    ano: Optional[int] = Query(None)
):
    c = int(c.strip()) if (c and c.strip().isdigit()) else None
    conn = conectar_db()
    hoje = date.today()

    if mes is None and ano is None:
        cur_chk = conn.cursor()
        if c:
            cur_chk.execute("SELECT dia_fechamento FROM cartoes WHERE id = ?", (c,))
            r_chk = cur_chk.fetchone()
            dia_fech_padrao = int(r_chk[0]) if r_chk and r_chk[0] else 1
        else:
            cur_chk.execute("SELECT dia_fechamento FROM cartoes ORDER BY id ASC LIMIT 1")
            r_chk = cur_chk.fetchone()
            dia_fech_padrao = int(r_chk[0]) if r_chk and r_chk[0] else 1

        # Se já passou do fechamento deste mês (ex: hoje > 01/11), fatura aberta padrão é o próximo ciclo (Dezembro/2026)
        if hoje.day >= dia_fech_padrao:
            if hoje.month == 12:
                mes = 1
                ano = hoje.year + 1
            else:
                mes = hoje.month + 1
                ano = hoje.year
        else:
            mes = hoje.month
            ano = hoje.year
    else:
        if ano is None:
            ano = hoje.year
        if mes is None or mes < 1 or mes > 12:
            mes = hoje.month

    garantir_schema_cartoes(conn)
    materializar_parcelas_futuras_cartao(conn)
    cur = conn.cursor()

    MESES_PT = [
        "", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
    ]
    mes_nome = MESES_PT[mes]
    nome_mes_ano = f"{mes_nome} {ano}"

    mes_ant = mes - 1 if mes > 1 else 12
    ano_ant = ano if mes > 1 else ano - 1
    mes_prox = mes + 1 if mes < 12 else 1
    ano_prox = ano if mes < 12 else ano + 1

    is_fatura_atual = (ano == hoje.year and mes == hoje.month)
    is_fatura_futura = (ano > hoje.year) or (ano == hoje.year and mes > hoje.month)
    is_fatura_passada = (ano < hoje.year) or (ano == hoje.year and mes < hoje.month)
    periodo_str = f"{ano:04d}-{mes:02d}"

    # Busca apenas os cartões reais cadastrados
    cur.execute("""
        SELECT id, nome, bandeira, limite_total, dia_fechamento, dia_vencimento, cor,
               COALESCE(ultimos_digitos, '0000') AS ultimos_digitos,
               COALESCE(titular, 'Carlos') AS titular,
               COALESCE(icone, '') AS icone
        FROM cartoes
        ORDER BY id ASC
    """)
    rows_crd = cur.fetchall()

    cartoes_dados = []
    cartao_ativo = None

    for r in rows_crd:
        cid = r["id"]
        nome = r["nome"]
        bandeira = r["bandeira"] or "Mastercard"
        lim_total = float(r["limite_total"] or 0.0)
        dia_fech = int(r["dia_fechamento"] or 1)
        dia_venc = int(r["dia_vencimento"] or 7)
        cor = r["cor"] or "#ea580c"
        digitos_raw = str(r["ultimos_digitos"] or "0000").strip()
        ultimos_digitos = digitos_raw[-4:].zfill(4) if digitos_raw else "0000"
        titular_cartao = (r["titular"] or "Carlos").strip()
        icone_cartao = (r["icone"] or "").strip() or resolver_icone_banco(nome)

        # 1. Total comprometido pendente de todo o cartão para o Limite Disponível Real
        if "inter" in nome.lower() or "aparecida" in nome.lower():
            cur.execute("""
                SELECT SUM(valor) FROM transacoes
                WHERE tipo = 'despesa'
                  AND pago = 0
                  AND (conta = ? OR conta_id = ? OR conta = 'Cartão Inter Aparecida' OR descricao LIKE '%Inter Aparecida%')
                  AND COALESCE(categoria, '') != 'Pagamento de fatura'
                  AND descricao NOT LIKE 'Pagamento de fatura%'
                  AND (grupo_parcelamento IS NULL OR grupo_parcelamento NOT LIKE 'pagaleve%')
            """, (nome, cid))
        else:
            cur.execute("""
                SELECT SUM(valor) FROM transacoes
                WHERE tipo = 'despesa'
                  AND pago = 0
                  AND (conta = ? OR conta_id = ?)
                  AND COALESCE(categoria, '') != 'Pagamento de fatura'
                  AND descricao NOT LIKE 'Pagamento de fatura%'
                  AND (grupo_parcelamento IS NULL OR grupo_parcelamento NOT LIKE 'pagaleve%')
            """, (nome, cid))
        r_comp = cur.fetchone()
        tot_comprometido = float(r_comp[0] or 0.0) if r_comp and r_comp[0] else 0.0

        # 2. Compras filtradas pelo mês e ano da fatura selecionada
        if "inter" in nome.lower() or "aparecida" in nome.lower():
            cur.execute("""
                SELECT id, data, descricao, valor, categoria, conta, pago,
                       grupo_parcelamento, numero_parcela, total_parcelas_compra, titular, COALESCE(juros, 0) as juros, ref_externa
                FROM transacoes
                WHERE tipo = 'despesa'
                  AND strftime('%Y-%m', data) = ?
                  AND (conta = ? OR conta_id = ? OR conta = 'Cartão Inter Aparecida' OR descricao LIKE '%Inter Aparecida%')
                  AND COALESCE(categoria, '') != 'Pagamento de fatura'
                  AND descricao NOT LIKE 'Pagamento de fatura%'
                  AND (grupo_parcelamento IS NULL OR grupo_parcelamento NOT LIKE 'pagaleve%')
                ORDER BY data ASC, id ASC
            """, (periodo_str, nome, cid))
        else:
            cur.execute("""
                SELECT id, data, descricao, valor, categoria, conta, pago,
                       grupo_parcelamento, numero_parcela, total_parcelas_compra, titular, COALESCE(juros, 0) as juros, ref_externa
                FROM transacoes
                WHERE tipo = 'despesa'
                  AND strftime('%Y-%m', data) = ?
                  AND (conta = ? OR conta_id = ?)
                  AND COALESCE(categoria, '') != 'Pagamento de fatura'
                  AND descricao NOT LIKE 'Pagamento de fatura%'
                  AND (grupo_parcelamento IS NULL OR grupo_parcelamento NOT LIKE 'pagaleve%')
                ORDER BY data ASC, id ASC
            """, (periodo_str, nome, cid))

        raw_compras = cur.fetchall()
        compras = []
        tot_fatura = 0.0

        for it in raw_compras:
            val = float(it["valor"] or 0.0)
            tot_fatura += val
            dt_venc_str = str(it["data"])[:10]
            try:
                dt_venc_fmt = datetime.datetime.strptime(dt_venc_str, "%Y-%m-%d").strftime("%d/%m/%Y")
            except Exception:
                dt_venc_fmt = dt_venc_str

            ref_ext = str(it["ref_externa"] or "")
            dt_compra_str = ""
            if "data_compra:" in ref_ext:
                try:
                    dt_compra_str = ref_ext.split("data_compra:")[1].strip().split()[0][:10]
                except Exception:
                    dt_compra_str = ""
            if not dt_compra_str:
                dt_compra_str = dt_venc_str

            try:
                dt_compra_fmt = datetime.datetime.strptime(dt_compra_str, "%Y-%m-%d").strftime("%d/%m/%Y")
            except Exception:
                dt_compra_fmt = dt_compra_str

            grupo_parc = str(it["grupo_parcelamento"] or "").strip()
            desc_lower = str(it["descricao"] or "").lower()
            is_fixo = (
                grupo_parc.startswith("fixa_") or
                grupo_parc.startswith("recorrencia_") or
                grupo_parc.startswith("fixo_") or
                "wellhub" in desc_lower or
                (not it["numero_parcela"] and it["total_parcelas_compra"] and "fixa" in grupo_parc.lower())
            )

            compras.append({
                "id": it["id"],
                "data": dt_venc_str,
                "data_vencimento": dt_venc_str,
                "data_vencimento_formatada": dt_venc_fmt,
                "data_compra": dt_compra_str,
                "data_compra_formatada": dt_compra_fmt,
                "data_formatada": dt_compra_fmt,  # Coluna agora exibe data da realização da compra
                "descricao": it["descricao"],
                "descricao_limpa": limpar_descricao_parcela(it["descricao"]),
                "valor": val,
                "categoria": it["categoria"] or "Cartão",
                "conta": it["conta"],
                "pago": 1 if it["pago"] == 1 else 0,
                "numero_parcela": it["numero_parcela"],
                "total_parcelas_compra": it["total_parcelas_compra"],
                "grupo_parcelamento": grupo_parc,
                "is_fixo": is_fixo,
                "titular": it["titular"] or titular_cartao,
                "juros": float(it["juros"] or 0.0)
            })

        lim_disp = max(0.0, lim_total - tot_fatura) if lim_total > 0 else 0.0
        pct_uso = (tot_fatura / lim_total * 100.0) if lim_total > 0 else (100.0 if tot_fatura > 0 else 0.0)
        total_pago = sum(float(it["valor"] or 0.0) for it in compras if it["pago"] == 1)
        total_pendente = sum(float(it["valor"] or 0.0) for it in compras if it["pago"] == 0)

        # Agrupamento de Gastos por Categoria da Fatura para Donut Chart
        PALETA_CORES_DONUT = [
            "#10b981", "#3b82f6", "#f59e0b", "#8b5cf6",
            "#ec4899", "#06b6d4", "#f97316", "#64748b"
        ]
        gastos_por_cat = {}
        for it in compras:
            c_nome = (it.get("categoria") or "Outros").strip()
            gastos_por_cat[c_nome] = gastos_por_cat.get(c_nome, 0.0) + float(it.get("valor") or 0.0)

        categorias_fatura = []
        offset_donut = 0.0
        for idx, (cat_nome, cat_val) in enumerate(sorted(gastos_por_cat.items(), key=lambda x: x[1], reverse=True)):
            pct = (cat_val / tot_fatura * 100.0) if tot_fatura > 0 else 0.0
            cor = PALETA_CORES_DONUT[idx % len(PALETA_CORES_DONUT)]
            categorias_fatura.append({
                "categoria": cat_nome,
                "valor": cat_val,
                "pct": round(pct, 1),
                "cor": cor,
                "dasharray": f"{pct:.2f} {max(0.0, 100.0 - pct):.2f}",
                "dashoffset": f"{-offset_donut:.2f}"
            })
            offset_donut += pct

        # Verifica se existe pagamento de fatura registrado para este cartão/mês na conta bancária
        cur.execute("""
            SELECT id, conta, valor FROM transacoes
            WHERE (ref_externa = ? OR ref_externa LIKE ?)
               OR (LOWER(categoria) = 'pagamento de fatura' AND strftime('%Y-%m', data) = ? AND (descricao LIKE ? OR ref_externa LIKE ?))
            LIMIT 1
        """, (f"fatura_cartao:{cid}:{periodo_str}", f"%fatura_cartao:{cid}:{periodo_str}%", periodo_str, f"%{nome}%", f"%fatura_cartao:{cid}:%"))
        pagamento_fatura_row = cur.fetchone()

        is_fatura_paga = (pagamento_fatura_row is not None) or (len(compras) > 0 and all(it["pago"] == 1 for it in compras) and tot_fatura > 0) or (is_fatura_passada and len(compras) > 0 and total_pendente == 0)

        c_info = {
            "is_fatura_paga": is_fatura_paga,
            "total_pago": total_pago,
            "total_pendente": total_pendente,
            "id": cid,
            "nome": nome,
            "bandeira": bandeira,
            "limite_total": lim_total,
            "total_fatura": tot_fatura,
            "total_comprometido": tot_comprometido,
            "limite_disponivel": lim_disp,
            "pct_uso": pct_uso,
            "dia_fechamento": dia_fech,
            "dia_vencimento": dia_venc,
            "cor": cor,
            "ultimos_digitos": ultimos_digitos,
            "titular": titular_cartao,
            "icone": icone_cartao,
            "compras": compras,
            "categorias_fatura": categorias_fatura
        }
        cartoes_dados.append(c_info)

        if c is not None and cid == c:
            cartao_ativo = c_info

    if not cartao_ativo and cartoes_dados:
        cartao_ativo = cartoes_dados[0]

    hierarquia_cerbasi = obter_hierarquia_cerbasi(conn)
    # Lista de categorias ordenadas sem duplicações em maiúsculo
    cats_desp_cartao = sorted([k for k in hierarquia_cerbasi.keys() if k.upper() != k or k in ['Pedro']])

    cur.execute("""
        SELECT id, nome, tipo
        FROM contas_config
        WHERE COALESCE(tipo, '') != 'cofrinho'
        ORDER BY id ASC
    """)
    contas_ativas = [dict(r) for r in cur.fetchall()]

    cur.execute("SELECT DISTINCT categoria FROM transacoes WHERE tipo = 'receita' AND categoria IS NOT NULL ORDER BY categoria ASC")
    cats_rec = [r[0] for r in cur.fetchall() if r[0]]
    if "Empréstimo / Aporte" not in cats_rec:
        cats_rec.insert(0, "Empréstimo / Aporte")

    conn.close()

    return templates.TemplateResponse(
        request=request,
        name="cartoes.html",
        context={
            "cartoes": cartoes_dados,
            "cartao_ativo": cartao_ativo,
            "mes_atual": f"{mes:02d}",
            "mes_selecionado": mes,
            "ano_selecionado": ano,
            "mes_ant": mes_ant,
            "ano_ant": ano_ant,
            "mes_prox": mes_prox,
            "ano_prox": ano_prox,
            "mes_nome": mes_nome,
            "nome_mes_ano": nome_mes_ano,
            "is_fatura_atual": is_fatura_atual,
            "is_fatura_futura": is_fatura_futura,
            "is_fatura_passada": is_fatura_passada,
            "bancos_disponiveis": BANCOS_DISPONIVEIS,
            "categorias_despesa": cats_desp_cartao,
            "categorias_receita": cats_rec,
            "contas_ativas": contas_ativas,
            "categorias_subcategorias": hierarquia_cerbasi,
            "categorias_subcategorias_json": json.dumps(hierarquia_cerbasi, ensure_ascii=False),
            "is_fatura_paga": cartao_ativo.get("is_fatura_paga", False) if cartao_ativo else False,
            "responsaveis": ["Carlos", "Fernanda", "Pedro", "Família", "Outro"],
            "hoje": date.today().strftime("%Y-%m-%d"),
            "active_tab": "cartoes"
        }
    )


@app.put("/api/cartoes/{cartao_id_param}")
@app.post("/api/cartoes/{cartao_id_param}")
@app.post("/api/cartoes/salvar")
@app.post("/cartoes/salvar")
async def api_salvar_cartao(request: Request, cartao_id_param: Optional[int] = None):
    """Cria ou edita um cartão de crédito real."""
    conn = conectar_db()
    try:
        garantir_schema_cartoes(conn)
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            data = await request.json()
        else:
            form = await request.form()
            data = dict(form)

        cartao_id_raw = data.get("id") or data.get("cartao_id") or cartao_id_param
        cartao_id = int(cartao_id_raw) if (cartao_id_raw and str(cartao_id_raw).strip().isdigit() and int(cartao_id_raw) > 0) else None

        nome = str(data.get("nome") or "").strip()
        if not nome:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Informe o nome do cartão."})

        bandeira = str(data.get("bandeira") or "Mastercard").strip()
        limite_raw = str(data.get("limite") if data.get("limite") is not None else (data.get("limite_total") or "0")).strip()
        if "," in limite_raw and "." in limite_raw:
            limite_raw = limite_raw.replace(".", "").replace(",", ".")
        elif "," in limite_raw:
            limite_raw = limite_raw.replace(",", ".")
        limite_total = float(limite_raw or 0.0)

        dia_fechamento = max(1, min(31, int(data.get("fechamento") or data.get("dia_fechamento") or 1)))
        dia_vencimento = max(1, min(31, int(data.get("vencimento") or data.get("dia_vencimento") or 7)))

        digitos_raw = re.sub(r"\D", "", str(data.get("ultimos_digitos") or "0000"))
        ultimos_digitos = digitos_raw[-4:].zfill(4) if digitos_raw else "0000"

        titular = str(data.get("titular") or "Carlos").strip() or "Carlos"
        cor = str(data.get("cor") or "#ea580c").strip() or "#ea580c"
        icone = str(data.get("icone") or "").strip() or resolver_icone_banco(nome)

        cur = conn.cursor()
        if cartao_id:
            cur.execute("SELECT nome FROM cartoes WHERE id = ?", (cartao_id,))
            row_ant = cur.fetchone()
            nome_antigo = row_ant["nome"] if row_ant else None

            cur.execute("""
                UPDATE cartoes
                SET nome = ?, bandeira = ?, limite_total = ?, dia_fechamento = ?,
                    dia_vencimento = ?, cor = ?, ultimos_digitos = ?, titular = ?, icone = ?
                WHERE id = ?
            """, (nome, bandeira, limite_total, dia_fechamento, dia_vencimento, cor, ultimos_digitos, titular, icone, cartao_id))

            if nome_antigo and nome_antigo != nome:
                cur.execute("UPDATE transacoes SET conta = ? WHERE conta = ? OR conta_id = ?", (nome, nome_antigo, cartao_id))

            conn.commit()
            return JSONResponse({
                "sucesso": True,
                "success": True,
                "cartao_id": cartao_id,
                "mensagem": f"Cartão '{nome}' atualizado com sucesso!"
            })
        else:
            cur.execute("""
                INSERT INTO cartoes (nome, bandeira, limite_total, dia_fechamento, dia_vencimento, cor, ultimos_digitos, titular, icone)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (nome, bandeira, limite_total, dia_fechamento, dia_vencimento, cor, ultimos_digitos, titular, icone))
            novo_id = cur.lastrowid
            conn.commit()
            return JSONResponse({
                "sucesso": True,
                "success": True,
                "cartao_id": novo_id,
                "mensagem": f"Cartão '{nome}' cadastrado com sucesso!"
            })
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/cartoes/{cartao_id}/excluir")
@app.post("/cartoes/{cartao_id}/excluir")
@app.post("/api/cartoes/excluir")
async def api_excluir_cartao(request: Request, cartao_id: Optional[int] = None):
    """Remove o cartão e limpa vínculos sem apagar transações financeiras."""
    conn = conectar_db()
    try:
        target_id = cartao_id
        if not target_id:
            content_type = request.headers.get("content-type", "")
            if "application/json" in content_type:
                payload = await request.json()
                target_id = int(payload.get("id") or payload.get("cartao_id") or 0)
            else:
                form = await request.form()
                target_id = int(form.get("id") or form.get("cartao_id") or 0)

        if not target_id:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "ID do cartão não informado."})

        cur = conn.cursor()
        cur.execute("SELECT nome FROM cartoes WHERE id = ?", (target_id,))
        row = cur.fetchone()
        nome_cartao = row["nome"] if row else ""

        # Limpa vínculo de ID sem apagar nenhuma transação financeira
        cur.execute("UPDATE transacoes SET conta_id = NULL WHERE conta_id = ?", (target_id,))
        cur.execute("DELETE FROM cartoes WHERE id = ?", (target_id,))
        conn.commit()

        return JSONResponse({
            "sucesso": True,
            "success": True,
            "mensagem": f"Cartão '{nome_cartao}' removido com sucesso (transações preservadas)."
        })
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


# =============================================================================
# ROTAS: PAGA LEVE (PIX 4X QUINZENAL)
# =============================================================================

@app.get("/pagaleve", response_class=HTMLResponse)
@app.get("/paga-leve", response_class=HTMLResponse)
@app.get("/paga_leve", response_class=HTMLResponse)
async def pagina_pagaleve(request: Request):
    conn = conectar_db()
    cur = conn.cursor()

    # 1. Contas Paga Leve (Carlos e Fernanda)
    cur.execute("SELECT * FROM pagaleve_contas WHERE ativo = 1 ORDER BY id ASC")
    contas_pl = [dict(r) for r in cur.fetchall()]

    # Contas bancárias disponíveis para débito
    cur.execute("""
        SELECT id, nome, tipo
        FROM contas_config
        WHERE COALESCE(tipo, '') != 'cofrinho'
        ORDER BY id ASC
    """)
    contas_bancarias = [dict(r) for r in cur.fetchall()]

    # 2. Metadados de compras cadastradas em pagaleve_compras
    cur.execute("SELECT * FROM pagaleve_compras ORDER BY id ASC")
    compras_meta = {r["grupo_parcelamento"]: dict(r) for r in cur.fetchall()}

    # 3. Transações de Paga Leve
    cur.execute("""
        SELECT id, data, descricao, valor, categoria, conta, conta_id, pago,
               grupo_parcelamento, numero_parcela, total_parcelas_compra, titular
        FROM transacoes
        WHERE tipo = 'despesa'
          AND (grupo_parcelamento LIKE 'pagaleve%' OR descricao LIKE '%Paga Leve%' OR descricao LIKE '%PagaLeve%')
        ORDER BY data ASC, id ASC
    """)
    trans_pl = [dict(r) for r in cur.fetchall()]

    grupos = {}
    for t in trans_pl:
        grp = t.get("grupo_parcelamento")
        if not grp:
            grp = re.sub(r' - Paga\s*Leve.*', '', t["descricao"], flags=re.I).strip()
        if grp not in grupos:
            grupos[grp] = []
        grupos[grp].append(t)

    contratos = []
    tot_aberto_geral = 0.0
    tot_pago_geral = 0.0
    aberto_carlos = 0.0
    aberto_fernanda = 0.0
    proximas_parcelas = []

    for grp_id, itens in grupos.items():
        meta = compras_meta.get(grp_id, {})
        nome = meta.get("descricao") or re.sub(r' - Paga\s*Leve.*', '', itens[0]["descricao"], flags=re.I).strip()
        total_parc = int(meta.get("total_parcelas") or max(len(itens), 4))
        titular = meta.get("titular") or itens[0].get("titular") or "Carlos"
        if titular in ("A Confirmar", "None", ""):
            titular = "Carlos"

        itens_sorted = sorted(itens, key=lambda x: (str(x["data"]), int(x["id"])))
        pago_itens = sum(float(r["valor"] or 0.0) for r in itens_sorted if r["pago"] == 1)
        aberto_itens = sum(float(r["valor"] or 0.0) for r in itens_sorted if r["pago"] != 1)

        # 1ª parcela no ato quitada antes do banco (para contratos históricos com menos de 4 itens registrados)
        parc_reg = len(itens_sorted)
        parc_anteriores_quitadas = max(0, total_parc - parc_reg)
        val_meta_orig = float(meta.get("valor_original") or 0.0)
        val_parc = float(meta.get("valor_parcela") or (val_meta_orig / total_parc if (total_parc > 0 and val_meta_orig > 0) else (itens_sorted[0]["valor"] if itens_sorted else 0.0)))
        valor_quitado_anterior = round(parc_anteriores_quitadas * val_parc, 2)

        pago_total = round(valor_quitado_anterior + pago_itens, 2)
        aberto_total = round(aberto_itens, 2)
        val_orig = round(pago_total + aberto_total, 2) if (pago_total + aberto_total) > 0 else val_meta_orig

        tot_aberto_geral += aberto_total
        tot_pago_geral += pago_total

        if "fernanda" in titular.lower():
            aberto_fernanda += aberto_total
        else:
            aberto_carlos += aberto_total

        pct = min(100.0, (pago_total / val_orig * 100.0)) if val_orig > 0 else 100.0

        parcelas_formatadas = []
        for idx, it in enumerate(itens_sorted, start=parc_anteriores_quitadas + 1):
            dt_s = str(it["data"])[:10]
            try:
                dt_f = datetime.datetime.strptime(dt_s, "%Y-%m-%d").strftime("%d/%m/%Y")
                dt_curta = datetime.datetime.strptime(dt_s, "%Y-%m-%d").strftime("%d/%m")
            except Exception:
                dt_f = dt_s
                dt_curta = dt_s

            num_p = it.get("numero_parcela") or idx
            tot_p = it.get("total_parcelas_compra") or total_parc

            parcelas_formatadas.append({
                "id": it["id"],
                "data": dt_s,
                "data_formatada": dt_curta,
                "data_completa": dt_f,
                "descricao": it["descricao"],
                "valor": float(it["valor"]),
                "pago": 1 if it["pago"] == 1 else 0,
                "numero_parcela": num_p,
                "total_parcelas": tot_p,
                "conta": it.get("conta") or "Mercado Pago",
                "categoria": it.get("categoria") or "Moradia/Contas"
            })
            if it["pago"] != 1:
                proximas_parcelas.append({
                    "data": dt_s,
                    "data_formatada": dt_curta,
                    "valor": float(it["valor"]),
                    "nome": nome,
                    "id": it["id"],
                    "titular": titular
                })

        contratos.append({
            "grupo_id": grp_id,
            "nome": nome,
            "titular": titular,
            "categoria": itens_sorted[0].get("categoria") or "Sem categoria",
            "conta": itens_sorted[0].get("conta") or "Mercado Pago",
            "valor_original": val_orig,
            "total_parcelas": total_parc,
            "valor_parcela": val_parc,
            "pago_total": pago_total,
            "aberto_total": aberto_total,
            "percentual_pago": pct,
            "status": "Quitada" if aberto_total <= 0.009 else "Ativa",
            "parcelas": parcelas_formatadas
        })

    conn.close()

    proximas_parcelas.sort(key=lambda x: x["data"])
    prox_venc = proximas_parcelas[0] if proximas_parcelas else None

    proximas_carlos = [p for p in proximas_parcelas if "fernanda" not in p["titular"].lower()]
    proximas_fernanda = [p for p in proximas_parcelas if "fernanda" in p["titular"].lower()]
    prox_venc_carlos = proximas_carlos[0] if proximas_carlos else None
    prox_venc_fernanda = proximas_fernanda[0] if proximas_fernanda else None

    contratos_ativos = [c for c in contratos if c["status"] == "Ativa"]
    contratos_quitados = [c for c in contratos if c["status"] == "Quitada"]

    contratos_carlos_ativos = [c for c in contratos_ativos if "fernanda" not in c["titular"].lower()]
    contratos_fernanda_ativos = [c for c in contratos_ativos if "fernanda" in c["titular"].lower()]

    contratos_carlos_quitados = [c for c in contratos_quitados if "fernanda" not in c["titular"].lower()]
    contratos_fernanda_quitados = [c for c in contratos_quitados if "fernanda" in c["titular"].lower()]

    hoje_iso = date.today().strftime("%Y-%m-%d")

    return templates.TemplateResponse(
        request=request,
        name="pagaleve.html",
        context={
            "contratos": contratos,
            "contratos_ativos": contratos_ativos,
            "contratos_quitados": contratos_quitados,
            "contratos_carlos_ativos": contratos_carlos_ativos,
            "contratos_fernanda_ativos": contratos_fernanda_ativos,
            "contratos_carlos_quitados": contratos_carlos_quitados,
            "contratos_fernanda_quitados": contratos_fernanda_quitados,
            "total_aberto_geral": tot_aberto_geral,
            "total_pago_geral": tot_pago_geral,
            "aberto_carlos": aberto_carlos,
            "aberto_fernanda": aberto_fernanda,
            "limite_carlos": 300.0,
            "disponivel_carlos": round(300.0 - aberto_carlos, 2),
            "proximo_vencimento": prox_venc,
            "prox_venc_carlos": prox_venc_carlos,
            "prox_venc_fernanda": prox_venc_fernanda,
            "contas_bancarias": contas_bancarias,
            "hoje_iso": hoje_iso,
            "categorias_subcategorias": CATEGORIAS_SUBCATEGORIAS,
            "categorias_subcategorias_json": json.dumps(CATEGORIAS_SUBCATEGORIAS, ensure_ascii=False),
            "active_tab": "pagaleve"
        }
    )


@app.post("/api/pagaleve/nova")
@app.post("/api/pagaleve/salvar")
async def api_pagaleve_nova_compra(request: Request):
    """
    Cadastra nova compra Paga Leve em 4x quinzenais:
    - 1ª parcela (entrada) quitada no ato e debitada da conta escolhida
    - 3 parcelas quinzenais pendentes com datas/valores editáveis
    """
    conn = conectar_db()
    try:
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            data = await request.json()
        else:
            form = await request.form()
            data = dict(form)

        descricao = str(data.get("descricao") or "").strip()
        if not descricao:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Informe a descrição da compra."})

        titular = str(data.get("titular") or "Carlos").strip()
        if titular not in ("Carlos", "Fernanda"):
            titular = "Carlos"

        categoria_raw = str(data.get("categoria") or "").strip()
        if not categoria_raw or categoria_raw.lower() in ("sem categoria", "none"):
            categoria = "Sem categoria"
        else:
            categoria = categoria_raw
        subcategoria = str(data.get("subcategoria") or "PagaLeve").strip() or "PagaLeve"

        val_raw = str(data.get("valor_total") or "0").strip()
        if "," in val_raw and "." in val_raw:
            val_raw = val_raw.replace(".", "").replace(",", ".")
        elif "," in val_raw:
            val_raw = val_raw.replace(",", ".")
        valor_total = round(float(val_raw or 0.0), 2)
        if valor_total <= 0:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "O valor total deve ser maior que zero."})

        # Processa Juros, Desconto e Motivo de Ajuste
        juros = round(converter_valor_monetario(data.get("juros") or 0.0), 2)
        desconto = round(converter_valor_monetario(data.get("desconto") or 0.0), 2)
        motivo_ajuste = str(data.get("motivo_ajuste") or "").strip()

        # O valor final é a base real para geração e divisão das parcelas
        valor_final = round(valor_total + juros - desconto, 2)
        if valor_final <= 0:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "O valor final após juros e descontos deve ser maior que zero."})

        data_entrada = str(data.get("data_entrada") or date.today().strftime("%Y-%m-%d"))[:10]
        try:
            dt_base = datetime.datetime.strptime(data_entrada, "%Y-%m-%d").date()
        except Exception:
            dt_base = date.today()
            data_entrada = dt_base.strftime("%Y-%m-%d")

        cur = conn.cursor()
        # Resolve conta de débito
        cur.execute("SELECT id, nome FROM contas_config WHERE COALESCE(tipo, '') != 'cofrinho' ORDER BY id ASC")
        contas_disp = cur.fetchall()
        mapa_id = {int(c["id"]): c["nome"] for c in contas_disp}
        mapa_nome = {str(c["nome"]).strip().lower(): int(c["id"]) for c in contas_disp}

        conta_req = data.get("conta_id") or data.get("conta") or "Mercado Pago"
        conta_id = None
        if str(conta_req).isdigit() and int(conta_req) in mapa_id:
            conta_id = int(conta_req)
        else:
            conta_id = mapa_nome.get(str(conta_req).strip().lower(), 1)
        conta_nome = mapa_id.get(conta_id, "Mercado Pago")

        # Gera ou lê as 4 parcelas enviadas pelo formulário calculadas em cima do valor final
        parcelas_req = data.get("parcelas")
        val_base = round(valor_final / 4.0, 2)
        val_p1_padrao = round(valor_final - (val_base * 3), 2)

        parcelas_final = []
        if isinstance(parcelas_req, list) and len(parcelas_req) == 4:
            for idx, p in enumerate(parcelas_req, start=1):
                dt_p = str(p.get("data") or (dt_base + timedelta(days=14 * (idx - 1))).strftime("%Y-%m-%d"))[:10]
                vp_raw = str(p.get("valor") if p.get("valor") is not None else (val_p1_padrao if idx == 1 else val_base))
                if "," in vp_raw and "." in vp_raw:
                    vp_raw = vp_raw.replace(".", "").replace(",", ".")
                elif "," in vp_raw:
                    vp_raw = vp_raw.replace(",", ".")
                vp = round(float(vp_raw or 0.0), 2)
                parcelas_final.append({
                    "numero": idx,
                    "data": dt_p,
                    "valor": vp,
                    "pago": 1 if idx == 1 else 0
                })
        else:
            for idx in range(1, 5):
                dt_p = (dt_base + timedelta(days=14 * (idx - 1))).strftime("%Y-%m-%d")
                vp = val_p1_padrao if idx == 1 else val_base
                parcelas_final.append({
                    "numero": idx,
                    "data": dt_p,
                    "valor": vp,
                    "pago": 1 if idx == 1 else 0
                })

        soma_parcelas = round(sum(p["valor"] for p in parcelas_final), 2)
        slug = re.sub(r"[^a-z0-9]+", "_", descricao.lower()).strip("_")[:20] or "compra"
        grp_id = f"pagaleve_{slug}_{int(datetime.datetime.now().timestamp())}"

        # Garante colunas em pagaleve_compras
        cur.execute("PRAGMA table_info(pagaleve_compras)")
        cols_plc = [c["name"] for c in cur.fetchall()]
        if "juros" not in cols_plc:
            cur.execute("ALTER TABLE pagaleve_compras ADD COLUMN juros REAL DEFAULT 0")
        if "desconto" not in cols_plc:
            cur.execute("ALTER TABLE pagaleve_compras ADD COLUMN desconto REAL DEFAULT 0")
        if "motivo_ajuste" not in cols_plc:
            cur.execute("ALTER TABLE pagaleve_compras ADD COLUMN motivo_ajuste TEXT")
        conn.commit()

        # 1. Registra contrato em pagaleve_compras
        cur.execute("""
            INSERT INTO pagaleve_compras (
                grupo_parcelamento, descricao, titular, valor_original,
                total_parcelas, valor_parcela, valor_financiado_total, data_compra, status,
                juros, desconto, motivo_ajuste
            ) VALUES (?, ?, ?, ?, 4, ?, ?, ?, 'ativa', ?, ?, ?)
        """, (grp_id, descricao, titular, valor_total, val_base, soma_parcelas, data_entrada, juros, desconto, motivo_ajuste))

        # 2. Insere as 4 parcelas em transacoes com divisão proporcional de juros/desconto
        j_base = round(juros / 4.0, 2)
        j_p1 = round(juros - (j_base * 3), 2)
        d_base = round(desconto / 4.0, 2)
        d_p1 = round(desconto - (d_base * 3), 2)

        ids_inseridos = []
        for p in parcelas_final:
            num = p["numero"]
            dt_p = p["data"]
            val_p = p["valor"]
            eh_paga = (num == 1)
            desc_parc = f"{descricao} - Paga Leve {num}/4"
            parc_juros = j_p1 if num == 1 else j_base
            parc_desconto = d_p1 if num == 1 else d_base

            cur.execute("""
                INSERT INTO transacoes (
                    data, data_liquidacao, descricao, valor, tipo, categoria, subcategoria,
                    conta, conta_id, pago, status_pagamento, grupo_parcelamento,
                    numero_parcela, total_parcelas_compra, titular, afeta_saldo_bancario,
                    juros, desconto, motivo_ajuste
                ) VALUES (?, ?, ?, ?, 'despesa', ?, ?, ?, ?, ?, ?, ?, ?, 4, ?, ?, ?, ?, ?)
            """, (
                dt_p,
                dt_p if eh_paga else None,
                desc_parc,
                val_p,
                categoria,
                subcategoria,
                conta_nome,
                conta_id,
                1 if eh_paga else 0,
                "PAGA" if eh_paga else "pendente",
                grp_id,
                num,
                titular,
                1 if eh_paga else 0,
                parc_juros,
                parc_desconto,
                motivo_ajuste
            ))
            tid = cur.lastrowid
            ids_inseridos.append(tid)

            # Registra o pagamento auditável da 1ª parcela (entrada paga no ato)
            if eh_paga:
                try:
                    saldo_service.registrar_pagamento(
                        conn=conn,
                        transacao_id=tid,
                        data_pagamento=dt_p,
                        valor_pago=val_p,
                        conta_id=conta_id,
                        afeta_saldo_bancario=1,
                        considerado_no_marco=0,
                        forma_pagamento="Pix",
                        observacao=f"Entrada 1/4 Paga Leve no ato: {descricao}"
                    )
                except Exception:
                    pass

        conn.commit()
        return JSONResponse({
            "sucesso": True,
            "grupo_id": grp_id,
            "ids": ids_inseridos,
            "mensagem": f"Compra '{descricao}' cadastrada com sucesso (1ª parcela quitada no ato e 3 quinzenais geradas)!"
        })
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/pagaleve/parcela/editar")
@app.post("/api/pagaleve/parcela/{parcela_id}/editar")
async def api_pagaleve_editar_parcela(request: Request, parcela_id: Optional[int] = None):
    """Permite editar individualmente a data de vencimento, o valor ou a descrição de uma parcela Paga Leve."""
    conn = conectar_db()
    try:
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            data = await request.json()
        else:
            form = await request.form()
            data = dict(form)

        tid = parcela_id or int(data.get("id") or data.get("parcela_id") or 0)
        if not tid:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "ID da parcela não informado."})

        nova_data = str(data.get("data") or "").strip()[:10]
        if not nova_data:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Informe a data de vencimento."})

        val_raw = str(data.get("valor") or "0").strip()
        if "," in val_raw and "." in val_raw:
            val_raw = val_raw.replace(".", "").replace(",", ".")
        elif "," in val_raw:
            val_raw = val_raw.replace(",", ".")
        novo_valor = round(float(val_raw or 0.0), 2)
        if novo_valor <= 0:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "O valor da parcela deve ser maior que zero."})

        nova_desc = str(data.get("descricao") or "").strip()

        cur = conn.cursor()
        cur.execute("SELECT id, descricao, pago, grupo_parcelamento FROM transacoes WHERE id = ?", (tid,))
        row = cur.fetchone()
        if not row:
            return JSONResponse(status_code=404, content={"sucesso": False, "erro": "Parcela não encontrada."})

        desc_final = nova_desc if nova_desc else row["descricao"]
        grp_id = row["grupo_parcelamento"]

        if row["pago"] == 1:
            cur.execute("""
                UPDATE transacoes
                SET data = ?, data_liquidacao = COALESCE(data_liquidacao, ?), valor = ?, descricao = ?
                WHERE id = ?
            """, (nova_data, nova_data, novo_valor, desc_final, tid))
        else:
            cur.execute("""
                UPDATE transacoes
                SET data = ?, valor = ?, descricao = ?
                WHERE id = ?
            """, (nova_data, novo_valor, desc_final, tid))

        # Atualiza valor_original em pagaleve_compras se todas as parcelas estiverem vinculadas
        if grp_id:
            cur.execute("SELECT COUNT(*), COALESCE(SUM(valor), 0) FROM transacoes WHERE grupo_parcelamento = ?", (grp_id,))
            cnt, soma = cur.fetchone()
            cur.execute("SELECT total_parcelas, valor_parcela FROM pagaleve_compras WHERE grupo_parcelamento = ?", (grp_id,))
            meta_row = cur.fetchone()
            if meta_row:
                tot_p = int(meta_row["total_parcelas"] or 4)
                vp_ant = float(meta_row["valor_parcela"] or 0.0)
                faltantes = max(0, tot_p - int(cnt or 0))
                novo_total_contrato = round(float(soma or 0.0) + (faltantes * vp_ant), 2)
                cur.execute("""
                    UPDATE pagaleve_compras
                    SET valor_original = ?, valor_financiado_total = ?
                    WHERE grupo_parcelamento = ?
                """, (novo_total_contrato, novo_total_contrato, grp_id))

        conn.commit()
        return JSONResponse({
            "sucesso": True,
            "id": tid,
            "data": nova_data,
            "valor": novo_valor,
            "mensagem": "Parcela atualizada com sucesso!"
        })
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/pagaleve/pagar-selecionadas")
@app.post("/api/pagaleve/antecipar")
async def api_pagaleve_pagar_selecionadas(request: Request):
    """
    Liquida em lote as parcelas Paga Leve selecionadas (pagamento / antecipação),
    registrando a saída correspondente na conta informada.
    """
    conn = conectar_db()
    try:
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            data = await request.json()
        else:
            form = await request.form()
            data = dict(form)

        raw_ids = data.get("parcela_ids") or data.get("ids") or []
        if isinstance(raw_ids, str):
            raw_ids = [int(x.strip()) for x in raw_ids.split(",") if x.strip().isdigit()]
        else:
            raw_ids = [int(x) for x in raw_ids if str(x).isdigit()]

        if not raw_ids:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Selecione ao menos uma parcela pendente."})

        data_pagamento = str(data.get("data_pagamento") or date.today().strftime("%Y-%m-%d"))[:10]

        cur = conn.cursor()
        cur.execute("SELECT id, nome FROM contas_config WHERE COALESCE(tipo, '') != 'cofrinho' ORDER BY id ASC")
        contas_disp = cur.fetchall()
        mapa_id = {int(c["id"]): c["nome"] for c in contas_disp}
        mapa_nome = {str(c["nome"]).strip().lower(): int(c["id"]) for c in contas_disp}

        conta_req = data.get("conta_id") or data.get("conta") or "Mercado Pago"
        if str(conta_req).isdigit() and int(conta_req) in mapa_id:
            conta_id = int(conta_req)
        else:
            conta_id = mapa_nome.get(str(conta_req).strip().lower(), 1)
        conta_nome = mapa_id.get(conta_id, "Mercado Pago")

        placeholders = ",".join("?" for _ in raw_ids)
        cur.execute(f"""
            SELECT id, descricao, valor, pago, grupo_parcelamento
            FROM transacoes
            WHERE id IN ({placeholders})
        """, tuple(raw_ids))
        parcelas_rows = cur.fetchall()

        pendentes = [r for r in parcelas_rows if r["pago"] != 1]
        if not pendentes:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "As parcelas selecionadas já estão quitadas."})

        def _sanitizar_pl(v_raw):
            if v_raw is None: return 0.0
            if isinstance(v_raw, (int, float)): return float(v_raw)
            s = str(v_raw).replace("R$", "").replace(" ", "").replace(".", "").replace(",", ".").strip()
            try: return float(s) if s else 0.0
            except Exception: return 0.0

        juros_pl = _sanitizar_pl(data.get("juros") or data.get("valor_encargos"))
        desconto_pl = _sanitizar_pl(data.get("desconto") or data.get("valor_desconto"))

        nominal_total = round(sum(float(r["valor"] or 0.0) for r in pendentes), 2)
        total_liquidado = round(nominal_total + juros_pl - desconto_pl, 2)
        qtd_liquidadas = len(pendentes)
        obs_lote = f"Saída Paga Leve ({qtd_liquidadas} parcela(s) - {formatar_moeda_br(total_liquidado)}) debitada em {conta_nome}"
        if juros_pl > 0: obs_lote += f" [+Juros: {formatar_moeda_br(juros_pl)}]"
        if desconto_pl > 0: obs_lote += f" [-Desc: {formatar_moeda_br(desconto_pl)}]"

        grupos_afetados = set()
        for idx, r in enumerate(pendentes):
            pid = int(r["id"])
            val_p = float(r["valor"] or 0.0)
            if r["grupo_parcelamento"]:
                grupos_afetados.add(r["grupo_parcelamento"])

            # Atribui juros/desconto na primeira parcela para ajuste contábil exato
            j_parc = juros_pl if idx == 0 else 0.0
            d_parc = desconto_pl if idx == 0 else 0.0
            val_efetivo = round(val_p + j_parc - d_parc, 2)

            saldo_service.registrar_pagamento(
                conn=conn,
                transacao_id=pid,
                data_pagamento=data_pagamento,
                valor_pago=val_efetivo,
                conta_id=conta_id,
                afeta_saldo_bancario=1,
                considerado_no_marco=0,
                forma_pagamento="Pix",
                observacao=obs_lote,
                tipo_ajuste_valor="juros_multa" if j_parc > 0 else ("desconto" if d_parc > 0 else "normal"),
                valor_encargos=j_parc,
                valor_desconto=d_parc
            )

        # Atualiza status para 'quitada' nos contratos que não possuem mais parcelas pendentes
        for grp in grupos_afetados:
            cur.execute("""
                SELECT COUNT(*) FROM transacoes
                WHERE grupo_parcelamento = ? AND (pago = 0 OR pago IS NULL)
            """, (grp,))
            restantes = cur.fetchone()[0]
            if restantes == 0:
                cur.execute("UPDATE pagaleve_compras SET status = 'quitada' WHERE grupo_parcelamento = ?", (grp,))

        conn.commit()
        return JSONResponse({
            "sucesso": True,
            "quantidade": qtd_liquidadas,
            "valor_total": total_liquidado,
            "valor_total_formatado": formatar_moeda_br(total_liquidado),
            "conta_nome": conta_nome,
            "mensagem": f"{qtd_liquidadas} parcela(s) liquidada(s) ({formatar_moeda_br(total_liquidado)}) com débito em {conta_nome}!"
        })
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


# =============================================================================
# ROTAS: MOTORISTA 99
# =============================================================================

def calcular_horas_periodo(hora_ini: Optional[str], hora_fim: Optional[str]) -> float:
    """Calcula a diferença em horas decimais entre dois horários HH:MM."""
    if not hora_ini or not hora_fim:
        return 0.0
    try:
        hi = [int(p) for p in str(hora_ini).strip().split(":")[:2]]
        hf = [int(p) for p in str(hora_fim).strip().split(":")[:2]]
        m_ini = hi[0] * 60 + hi[1]
        m_fim = hf[0] * 60 + hf[1]
        diff = m_fim - m_ini
        if diff < 0:  # Virada de meia-noite
            diff += 24 * 60
        return round(diff / 60.0, 2)
    except Exception:
        return 0.0


# =============================================================================
# ROTAS: PLANEJAMENTO & ANÁLISE FINANCEIRA
# =============================================================================

@app.get("/planejamento", response_class=HTMLResponse)
async def pagina_planejamento(
    request: Request,
    mes: Optional[int] = Query(None),
    ano: Optional[int] = Query(None),
    periodo: Optional[str] = Query(None),
    ordem: Optional[str] = Query("crescente")
):
    conn = conectar_db()
    hoje = date.today()

    if periodo and "-" in str(periodo):
        try:
            parts = periodo.strip().split("-")
            ano = int(parts[0])
            mes = int(parts[1])
        except Exception:
            pass

    if ano is None:
        ano = hoje.year
    if mes is None or mes < 1 or mes > 12:
        mes = hoje.month

    MESES_PT = [
        "", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
    ]
    mes_nome = MESES_PT[mes]

    if mes == 1:
        mes_ant, ano_ant = 12, ano - 1
    else:
        mes_ant, ano_ant = mes - 1, ano

    if mes == 12:
        mes_prox, ano_prox = 1, ano + 1
    else:
        mes_prox, ano_prox = mes + 1, ano

    eh_mes_atual = (ano == hoje.year and mes == hoje.month)

    # Regra: Na ausência de preferência, use data crescente.
    ordem_req = (ordem or "").strip().lower()
    eh_decrescente = (ordem_req in ("decrescente", "desc"))
    ordem_atual = "decrescente" if eh_decrescente else "crescente"

    inicio_mes = f"{ano}-{mes:02d}-01"
    ultimo_dia = calendar.monthrange(ano, mes)[1]
    fim_mes = f"{ano}-{mes:02d}-{ultimo_dia:02d}"

    opcoes_periodo = []
    anos_disp = sorted(list({hoje.year - 1, hoje.year, ano, ano + 1}))
    for a in anos_disp:
        for m in range(1, 13):
            opcoes_periodo.append({
                "valor": f"{a}-{m:02d}",
                "label": f"{MESES_PT[m]} {a}",
                "mes": m,
                "ano": a,
                "selecionado": (a == ano and m == mes)
            })

    cur = conn.cursor()

    # 1. Receitas e Despesas do Mês Selecionado
    cur.execute("""
        SELECT 
            COALESCE(SUM(CASE WHEN tipo = 'receita' AND pago = 1 THEN valor ELSE 0 END), 0) as receitas_pagas,
            COALESCE(SUM(CASE WHEN tipo = 'receita' THEN valor ELSE 0 END), 0) as total_receitas,
            COALESCE(SUM(CASE WHEN tipo = 'despesa' AND pago = 1 THEN valor ELSE 0 END), 0) as despesas_pagas,
            COALESCE(SUM(CASE WHEN tipo = 'despesa' THEN valor ELSE 0 END), 0) as total_despesas
        FROM transacoes
        WHERE data BETWEEN ? AND ?
    """, (inicio_mes, fim_mes))
    tot_row = cur.fetchone()
    receitas_pagas = float(tot_row[0]) if tot_row else 0.0
    total_receitas = float(tot_row[1]) if tot_row else 0.0
    despesas_pagas = float(tot_row[2]) if tot_row else 0.0
    total_despesas = float(tot_row[3]) if tot_row else 0.0

    resultado_operacional = round(receitas_pagas - despesas_pagas, 2)

    # 2. Compromissos e Atrasadas
    hoje_iso = hoje.strftime("%Y-%m-%d")
    cur.execute("""
        SELECT COALESCE(SUM(valor), 0), COUNT(*)
        FROM transacoes
        WHERE tipo = 'despesa' AND pago = 0 AND data < ?
    """, (hoje_iso,))
    row_atr = cur.fetchone()
    total_atrasadas = float(row_atr[0]) if row_atr else 0.0
    qtd_atrasadas = int(row_atr[1]) if row_atr else 0

    cur.execute("""
        SELECT COALESCE(SUM(valor), 0), COUNT(*)
        FROM transacoes
        WHERE tipo = 'despesa' AND pago = 0 AND data BETWEEN ? AND ?
    """, (inicio_mes, fim_mes))
    row_pend_mes = cur.fetchone()
    total_pendente_mes = float(row_pend_mes[0]) if row_pend_mes else 0.0

    # 3. Saldo em Caixa Livre Consolidado
    res_saldo = saldo_service.calcular_saldo_consolidado(conn)
    saldo_caixa = float(res_saldo.get("saldo_consolidado", 0.0))

    # 4. INDICADOR DE SAÚDE FINANCEIRA (Score 0 a 100)
    # A) Superávit / Margem de Poupança (0 a 40 pts)
    if receitas_pagas > 0:
        tx_poupanca = (receitas_pagas - despesas_pagas) / receitas_pagas
        if tx_poupanca >= 0.20:
            pts_poupanca = 40
        elif tx_poupanca >= 0.10:
            pts_poupanca = 32
        elif tx_poupanca >= 0.0:
            pts_poupanca = 24
        elif tx_poupanca >= -0.20:
            pts_poupanca = 14
        else:
            pts_poupanca = 5
    else:
        pts_poupanca = 20 if despesas_pagas == 0 else 5

    # B) Dívidas e Atrasadas (0 a 30 pts)
    if total_atrasadas == 0:
        pts_dividas = 30
    elif total_atrasadas < 150:
        pts_dividas = 22
    elif total_atrasadas < 500:
        pts_dividas = 12
    else:
        pts_dividas = 5

    # C) Caixa Livre / Liquidez (0 a 30 pts)
    if saldo_caixa >= 300:
        pts_caixa = 30
    elif saldo_caixa >= 100:
        pts_caixa = 22
    elif saldo_caixa > 0:
        pts_caixa = 15
    else:
        pts_caixa = 2

    score_saude = min(100, max(0, pts_poupanca + pts_dividas + pts_caixa))

    if score_saude >= 80:
        status_saude = "Excelente"
        cor_saude = "emerald"
        msg_saude = "Finanças com superávit consistente e liquidez positiva. Excelente momento para fortalecer reservas e cofrinhos."
    elif score_saude >= 60:
        status_saude = "Equilibrada"
        cor_saude = "amber"
        msg_saude = "Contas sob controle com margem operacional estável. Mantenha os limites de orçamento para expandir o caixa."
    elif score_saude >= 40:
        status_saude = "Atenção"
        cor_saude = "orange"
        msg_saude = "Despesas próximas da receita ou compromissos pendentes. Monitore os limites das categorias para evitar deficit."
    else:
        status_saude = "Crítica"
        cor_saude = "rose"
        msg_saude = "Alerta de pressão no fluxo de caixa. Priorize a quitação de atrasadas e contenção imediata de gastos variáveis."

    # 5. ORÇAMENTO POR CATEGORIA (Budget vs Realizado)
    cur.execute("CREATE TABLE IF NOT EXISTS limites_categoria (categoria TEXT PRIMARY KEY, limite REAL NOT NULL)")
    cur.execute("SELECT categoria, limite FROM limites_categoria")
    limites_db = {r[0]: float(r[1]) for r in cur.fetchall()}

    cur.execute("""
        SELECT categoria, COALESCE(SUM(valor), 0) as gasto_real, COUNT(*) as qtd
        FROM transacoes
        WHERE tipo = 'despesa' AND data BETWEEN ? AND ?
        GROUP BY categoria
        ORDER BY gasto_real DESC
    """, (inicio_mes, fim_mes))
    rows_cats = cur.fetchall()

    gastos_por_cat = {}
    for r in rows_cats:
        c_orig = (r[0] or "Outros").strip()
        gastos_por_cat[c_orig] = {
            "gasto_real": round(float(r[1]), 2),
            "qtd": int(r[2])
        }

    todas_categorias = sorted(list(set(list(gastos_por_cat.keys()) + list(limites_db.keys()))))

    orcamento_categorias = []
    total_orcado_geral = 0.0
    total_gasto_com_limite = 0.0
    total_gasto_geral = 0.0
    qtd_sem_limite = 0

    for cat in todas_categorias:
        gasto_info = gastos_por_cat.get(cat, {"gasto_real": 0.0, "qtd": 0})
        g_real = gasto_info["gasto_real"]
        total_gasto_geral += g_real

        tem_limite = cat in limites_db
        if tem_limite:
            limite = limites_db[cat]
            total_orcado_geral += limite
            total_gasto_com_limite += g_real
            pct = round((g_real / limite) * 100, 1) if limite > 0 else 0.0
            pct_barra = min(100.0, pct)
            dif = round(limite - g_real, 2)

            if pct < 80:
                status_cor = "emerald"
                status_texto = "Dentro do Orçamento"
            elif pct <= 100:
                status_cor = "amber"
                status_texto = "Perto do Limite"
            else:
                status_cor = "rose"
                status_texto = "Orçamento Estourado!"
        else:
            limite = None
            pct = None
            pct_barra = 0.0
            dif = None
            status_cor = "slate"
            status_texto = "Sem limite definido"
            qtd_sem_limite += 1

        cat_lower = cat.lower()
        if "combust" in cat_lower or "abast" in cat_lower:
            icone = "⛽"
        elif "supermerc" in cat_lower or "feira" in cat_lower or "alimen" in cat_lower:
            icone = "🛒"
        elif "habit" in cat_lower or "moradia" in cat_lower or "contas" in cat_lower:
            icone = "🏠"
        elif "saude" in cat_lower or "saúde" in cat_lower or "medic" in cat_lower:
            icone = "💊"
        elif "veic" in cat_lower or "veíc" in cat_lower or "manut" in cat_lower or "ipva" in cat_lower:
            icone = "🚗"
        elif "restaur" in cat_lower or "padaria" in cat_lower or "lanche" in cat_lower:
            icone = "🍔"
        elif "stream" in cat_lower or "assina" in cat_lower:
            icone = "📺"
        elif "pessoal" in cat_lower or "barbearia" in cat_lower:
            icone = "✂️"
        elif "acordo" in cat_lower or "divida" in cat_lower or "dívida" in cat_lower or "emprést" in cat_lower:
            icone = "📑"
        else:
            icone = "📦"

        orcamento_categorias.append({
            "categoria": cat,
            "icone": icone,
            "gasto_real": g_real,
            "orcado": limite,
            "tem_limite": tem_limite,
            "diferenca": dif,
            "percentual": pct,
            "percentual_barra": pct_barra,
            "status_cor": status_cor,
            "status_texto": status_texto,
            "qtd_transacoes": gasto_info["qtd"]
        })

    orcamento_categorias.sort(key=lambda x: x["gasto_real"], reverse=True)
    pct_geral_orcamento = round((total_gasto_com_limite / total_orcado_geral) * 100, 1) if total_orcado_geral > 0 else 0.0

    # 6. JUROS E DESCONTOS NO MÊS SELECIONADO
    # Descontos de despesas gerais (tabela transacoes)
    cur.execute("""
        SELECT 
            COALESCE(SUM(CASE WHEN juros > 0 THEN juros ELSE 0 END), 0) as total_juros_mes,
            COALESCE(SUM(CASE WHEN desconto > 0 AND (categoria != 'Combustível (Trabalho)' OR categoria IS NULL) THEN desconto ELSE 0 END), 0) as total_descontos_transacoes
        FROM transacoes
        WHERE data BETWEEN ? AND ?
    """, (inicio_mes, fim_mes))
    row_jd = cur.fetchone()
    total_juros_mes = round(float(row_jd[0]), 2) if row_jd else 0.0
    total_descontos_transacoes = round(float(row_jd[1]), 2) if row_jd else 0.0

    # Descontos da tabela veiculo_abastecimentos (Economia 99 Abastece, SouTag, Shell Box, etc.)
    cur.execute("""
        SELECT COALESCE(SUM(CAST(NULLIF(TRIM(CAST(desconto AS TEXT)), '') AS NUMERIC)), 0) as total_descontos_abast
        FROM veiculo_abastecimentos
        WHERE SUBSTR(data, 1, 10) BETWEEN ? AND ? AND CAST(NULLIF(TRIM(CAST(desconto AS TEXT)), '') AS NUMERIC) > 0
    """, (inicio_mes, fim_mes))
    row_ab_desc = cur.fetchone()
    total_descontos_abast = round(float(row_ab_desc[0]), 2) if row_ab_desc else 0.0

    total_descontos_mes = round(total_descontos_transacoes + total_descontos_abast, 2)

    cur.execute("""
        SELECT id, data, descricao, categoria, valor, juros, desconto, COALESCE(motivo_ajuste, '') as motivo_ajuste, pago, conta
        FROM transacoes
        WHERE (juros > 0 OR (desconto > 0 AND (categoria != 'Combustível (Trabalho)' OR categoria IS NULL))) AND data BETWEEN ? AND ?
        ORDER BY data DESC, id DESC
    """, (inicio_mes, fim_mes))
    rows_aj = cur.fetchall()
    lancamentos_ajustes = []
    for r in rows_aj:
        dt_str = str(r[1])[:10]
        try:
            dt_fmt = datetime.datetime.strptime(dt_str, "%Y-%m-%d").strftime("%d/%m")
        except Exception:
            dt_fmt = dt_str
        lancamentos_ajustes.append({
            "id": r[0],
            "data": dt_str,
            "data_formatada": dt_fmt,
            "descricao": r[2] or "Sem descrição",
            "categoria": r[3] or "Geral",
            "valor": float(r[4] or 0.0),
            "juros": float(r[5] or 0.0),
            "desconto": float(r[6] or 0.0),
            "motivo_ajuste": r[7] or "",
            "pago": int(r[8] or 0),
            "conta": r[9] or "Mercado Pago"
        })

    # Inclui no detalhamento dos descontos os abastecimentos com economia do mês
    cur.execute("""
        SELECT id, data, combustivel, litros, preco_litro, valor_pago, desconto, app_desconto, posto, conta
        FROM veiculo_abastecimentos
        WHERE SUBSTR(data, 1, 10) BETWEEN ? AND ? AND CAST(NULLIF(TRIM(CAST(desconto AS TEXT)), '') AS NUMERIC) > 0
        ORDER BY data DESC, id DESC
    """, (inicio_mes, fim_mes))
    rows_ab = cur.fetchall()
    for ab in rows_ab:
        dt_str = str(ab[1])[:10]
        try:
            dt_fmt = datetime.datetime.strptime(dt_str, "%Y-%m-%d").strftime("%d/%m")
        except Exception:
            dt_fmt = dt_str
        comb = ab[2] or "Combustível"
        app_origem = ab[7] or "99 Abastece"
        val_desc = float(ab[6] or 0.0)
        lancamentos_ajustes.append({
            "id": f"abast-{ab[0]}",
            "data": dt_str,
            "data_formatada": dt_fmt,
            "descricao": f"Abastecimento {comb} - Economia {app_origem}: {formatar_moeda_br(val_desc)}",
            "categoria": "Combustível (Trabalho)",
            "valor": float(ab[5] or 0.0),
            "juros": 0.0,
            "desconto": val_desc,
            "motivo_ajuste": f"Economia via {app_origem}",
            "pago": 1,
            "conta": ab[9] or "Mercado Pago"
        })

    # Ordena todos os lançamentos com juros ou descontos por data decrescente
    lancamentos_ajustes.sort(key=lambda x: str(x["data"]), reverse=True)

    # =========================================================================
    # MÓDULO DE RENDA VARIÁVEL, CENÁRIOS E CALENDÁRIO ANUAL
    # =========================================================================
    import planejamento_anual_service
    renda_analise = planejamento_anual_service.analisar_historico_renda(conn, 12, ano, mes)
    margem_drive = planejamento_anual_service.obter_margem_operacional_drive(conn, ano, mes)
    comp_cenarios = planejamento_anual_service.comparar_cenarios_com_despesas(conn, ano, mes, renda_analise["cenarios"])
    calendario_anual = planejamento_anual_service.obter_calendario_anual(conn, ano, mes)
    naturezas_disponiveis = planejamento_anual_service.NATUREZAS_ORCAMENTARIAS

    conn.close()

    return templates.TemplateResponse(
        request=request,
        name="planejamento.html",
        context={
            "renda_analise": renda_analise,
            "margem_drive": margem_drive,
            "comp_cenarios": comp_cenarios,
            "calendario_anual": calendario_anual,
            "naturezas_disponiveis": naturezas_disponiveis,
            "mes": mes,
            "ano": ano,
            "hoje_formatado": hoje.strftime("%d/%m/%Y"),
            "mes_nome": mes_nome,
            "mes_ant": mes_ant,
            "ano_ant": ano_ant,
            "mes_prox": mes_prox,
            "ano_prox": ano_prox,
            "eh_mes_atual": eh_mes_atual,
            "opcoes_periodo": opcoes_periodo,
            "receitas_pagas": receitas_pagas,
            "total_receitas": total_receitas,
            "despesas_pagas": despesas_pagas,
            "total_despesas": total_despesas,
            "resultado_operacional": resultado_operacional,
            "total_atrasadas": total_atrasadas,
            "qtd_atrasadas": qtd_atrasadas,
            "total_pendente_mes": total_pendente_mes,
            "saldo_caixa": saldo_caixa,
            "score_saude": score_saude,
            "pts_poupanca": pts_poupanca,
            "pts_dividas": pts_dividas,
            "pts_caixa": pts_caixa,
            "status_saude": status_saude,
            "cor_saude": cor_saude,
            "msg_saude": msg_saude,
            "orcamento_categorias": orcamento_categorias,
            "total_orcado_geral": total_orcado_geral,
            "total_gasto_com_limite": total_gasto_com_limite,
            "total_gasto_geral": total_gasto_geral,
            "qtd_sem_limite": qtd_sem_limite,
            "pct_geral_orcamento": pct_geral_orcamento,
            "total_juros_mes": total_juros_mes,
            "total_descontos_mes": total_descontos_mes,
            "lancamentos_ajustes": lancamentos_ajustes,
            "active_tab": "planejamento"
        }
    )


@app.post("/api/planejamento/limite")
async def api_salvar_limite_categoria(
    categoria: str = Form(...),
    limite: Any = Form(...)
):
    val_limite = converter_valor_monetario(limite)
    if val_limite < 0:
        return JSONResponse(status_code=400, content={"status": "erro", "erro": "Limite não pode ser negativo."})

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("CREATE TABLE IF NOT EXISTS limites_categoria (categoria TEXT PRIMARY KEY, limite REAL NOT NULL)")
        cur.execute("""
            INSERT INTO limites_categoria (categoria, limite)
            VALUES (?, ?)
            ON CONFLICT(categoria) DO UPDATE SET limite = excluded.limite
        """, (categoria.strip(), val_limite))
        conn.commit()
        return {"status": "sucesso", "sucesso": True, "mensagem": f"Orçamento da categoria '{categoria}' atualizado para {formatar_moeda_br(val_limite)}!"}
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"status": "erro", "erro": str(e)})
    finally:
        conn.close()


def calcular_metricas_drive_consolidado(conn, turnos=None, ano=None, mes=None):
    """Calcula de forma consolidada os indicadores operacionais de Drive por período."""
    hoje = date.today()
    if ano is None:
        ano = hoje.year
    if mes is None or mes < 1 or mes > 12:
        mes = hoje.month

    hoje_str = hoje.strftime("%Y-%m-%d")
    eh_mes_atual = (ano == hoje.year and mes == hoje.month)
    ultimo_dia = calendar.monthrange(ano, mes)[1]
    inicio_mes = f"{ano}-{mes:02d}-01"
    fim_mes = f"{ano}-{mes:02d}-{ultimo_dia:02d}"

    MESES_PT = [
        "", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
    ]
    mes_nome = MESES_PT[mes]

    cur = conn.cursor()
    inicio_semana = (hoje - timedelta(days=hoje.weekday())).strftime("%Y-%m-%d")
    fim_semana = (hoje + timedelta(days=6 - hoje.weekday())).strftime("%Y-%m-%d")

    dia_ref = min(hoje.day if eh_mes_atual else ultimo_dia, ultimo_dia)
    data_ref_drive = date(ano, mes, dia_ref)
    prod_99 = saldo_service.obter_producao_consolidada_99(conn, data_ref=data_ref_drive)
    total_mes_bruto = float(prod_99.get("total_mes_bruto", 0.0))
    semana_bruto = float(prod_99.get("semana", {}).get("bruto", 0.0))

    if turnos is None:
        cur.execute("""
            SELECT id, data, horas, km, ganho_bruto, combustivel, status_turno
            FROM turnos
            ORDER BY data DESC, id DESC
        """)
        turnos = []
        for r in cur.fetchall():
            turnos.append({
                "id": r["id"],
                "data": str(r["data"])[:10],
                "km": float(r["km"] or 0.0),
                "ganho_bruto": float(r["ganho_bruto"] or 0.0),
                "combustivel": float(r["combustivel"] or 0.0),
                "horas": float(r["horas"] or 0.0),
                "status_turno": str(r["status_turno"] or "FINALIZADO")
            })

    cur.execute("PRAGMA table_info(veiculo_abastecimentos)")
    cols_ab = [c[1] if isinstance(c, tuple) else c["name"] for c in cur.fetchall()]
    if "app_desconto" not in cols_ab:
        cur.execute("ALTER TABLE veiculo_abastecimentos ADD COLUMN app_desconto TEXT DEFAULT 'Nenhum'")
        conn.commit()

    cur.execute("""
        SELECT id, data, valor_bruto, desconto, valor_pago, litros, combustivel,
               preco_litro, posto, hodometro, observacao, COALESCE(app_desconto, '') as app_desconto,
               COALESCE(conta, 'Dinheiro / Carteira') as conta, transacao_id,
               COALESCE(split_pagamento, 0) as split_pagamento,
               conta_2, conta_2_id, valor_pago_1, valor_pago_2, transacao_2_id
        FROM veiculo_abastecimentos
        ORDER BY data DESC, id DESC
    """)
    abasts_raw = cur.fetchall()
    abastecimentos = []
    for a in abasts_raw:
        dt_str = str(a["data"])[:10]
        try:
            dt_fmt = datetime.datetime.strptime(dt_str, "%Y-%m-%d").strftime("%d/%m")
        except Exception:
            dt_fmt = dt_str

        val_pago = round(float(a["valor_pago"] or 0.0), 2)
        val_bomba = round(float(a["valor_bruto"] or val_pago), 2)
        economia = round(max(0.0, val_bomba - val_pago), 2) if val_bomba > val_pago else round(float(a["desconto"] or 0.0), 2)
        if val_bomba < val_pago + economia:
            val_bomba = round(val_pago + economia, 2)

        pct_economia = round((economia / val_bomba) * 100.0, 1) if (val_bomba > 0 and economia > 0) else 0.0
        lits = round(float(a["litros"] or 0.0), 3)
        preco_real_litro = round(val_pago / lits, 3) if lits > 0 else float(a["preco_litro"] or 0.0)
        preco_bomba_litro = round(val_bomba / lits, 3) if lits > 0 else preco_real_litro

        app_raw = (a["app_desconto"] or "").strip()
        obs_str = a["observacao"] or ""
        if not app_raw or app_raw == "Nenhum":
            if economia > 0:
                obs_low = obs_str.lower()
                if "99" in obs_low:
                    app_nome = "99 Abastece"
                elif "shell" in obs_low:
                    app_nome = "Shell Box"
                elif "soutag" in obs_low:
                    app_nome = "SouTag"
                elif "premmia" in obs_low:
                    app_nome = "Premmia"
                else:
                    app_nome = "Posto / Outro"
            else:
                app_nome = "Nenhum"
        else:
            app_nome = app_raw

        economia_badge = f"Economia de {formatar_moeda_br(economia)} ({pct_economia:.1f}%) via {app_nome}" if economia > 0 else ""

        eh_split = int(a["split_pagamento"] or 0) == 1
        c2_str = str(a["conta_2"] or "").strip()
        val_1 = round(float(a["valor_pago_1"] if a["valor_pago_1"] is not None else val_pago), 2)
        val_2 = round(float(a["valor_pago_2"] or 0.0), 2)
        if eh_split and c2_str:
            conta_label = f"{a['conta']} ({formatar_moeda_br(val_1)}) + {c2_str} ({formatar_moeda_br(val_2)})"
        else:
            conta_label = a["conta"] or "Dinheiro / Carteira"

        abastecimentos.append({
            "id": a["id"],
            "data": dt_str,
            "data_formatada": dt_fmt,
            "valor_bomba": val_bomba,
            "valor_pago": val_pago,
            "economia": economia,
            "pct_economia": pct_economia,
            "app_desconto": app_nome,
            "economia_badge": economia_badge,
            "litros": lits,
            "combustivel": a["combustivel"] or "Etanol",
            "preco_litro": preco_real_litro,
            "preco_bomba_litro": preco_bomba_litro,
            "posto": a["posto"] or "Posto de Combustível",
            "conta": a["conta"] or "Dinheiro / Carteira",
            "conta_label": conta_label,
            "split_pagamento": 1 if eh_split else 0,
            "conta_2": c2_str,
            "conta_2_id": a["conta_2_id"],
            "valor_pago_1": val_1,
            "valor_pago_2": val_2,
            "transacao_2_id": a["transacao_2_id"],
            "hodometro": float(a["hodometro"] or 0.0),
            "observacao": obs_str,
            "transacao_id": a["transacao_id"]
        })

    tot_litros_global = sum(a["litros"] for a in abastecimentos)
    tot_pago_global = sum(a["valor_pago"] for a in abastecimentos)
    tot_km_global = sum(t["km"] for t in turnos)
    custo_km_global = round(tot_pago_global / tot_km_global, 2) if (tot_km_global > 0 and tot_pago_global > 0) else 0.28
    kml_global = round(tot_km_global / tot_litros_global, 2) if (tot_litros_global > 0 and tot_km_global > 0) else 0.0

    def calcular_metricas(p_tipo):
        if p_tipo == "hoje":
            t_filtro = [t for t in turnos if t["data"] == hoje_str]
            a_filtro = [a for a in abastecimentos if a["data"] == hoje_str]
            bruto = sum(t["ganho_bruto"] for t in t_filtro)
            abast_real = sum(a["valor_pago"] for a in a_filtro)
            tot_litros = sum(a["litros"] for a in a_filtro)
            tot_econ = sum(a["economia"] for a in a_filtro)
            tot_km = sum(t["km"] for t in t_filtro)
            tot_horas = sum(t["horas"] for t in t_filtro if t["status_turno"].upper() != "EM_ANDAMENTO")
            comb_est = sum(t["combustivel"] for t in t_filtro)
            consumo_km = round(abast_real / tot_km, 2) if (tot_km > 0 and abast_real > 0) else (custo_km_global if tot_km > 0 else 0.0)
            kml_periodo = round(tot_km / tot_litros, 2) if (tot_km > 0 and tot_litros > 0) else kml_global
            caixa_liquido = bruto - abast_real
            sub_bruto = f"{len(t_filtro)} turno(s) hoje"
            sub_abast = f"{tot_litros:.2f} L • Econ: {formatar_moeda_br(tot_econ)}" if tot_econ > 0 else f"{len(a_filtro)} abastecimento(s) hoje"
            sub_km = f"{kml_periodo:.1f} km/L • {round(tot_km, 1)} km hoje" if kml_periodo > 0 else f"{round(tot_km, 1)} km hoje"
            sub_liq = "Bruto (-) Valor Pago Real"

        elif p_tipo == "semana":
            t_filtro = [t for t in turnos if inicio_semana <= t["data"] <= fim_semana]
            a_filtro = [a for a in abastecimentos if inicio_semana <= a["data"] <= fim_semana]
            bruto = sum(t["ganho_bruto"] for t in t_filtro) if t_filtro else semana_bruto
            abast_real = sum(a["valor_pago"] for a in a_filtro)
            tot_litros = sum(a["litros"] for a in a_filtro)
            tot_econ = sum(a["economia"] for a in a_filtro)
            tot_km = sum(t["km"] for t in t_filtro)
            tot_horas = sum(t["horas"] for t in t_filtro if t["status_turno"].upper() != "EM_ANDAMENTO")
            comb_est = sum(t["combustivel"] for t in t_filtro)
            consumo_km = round(abast_real / tot_km, 2) if (tot_km > 0 and abast_real > 0) else custo_km_global
            kml_periodo = round(tot_km / tot_litros, 2) if (tot_km > 0 and tot_litros > 0) else kml_global
            caixa_liquido = bruto - abast_real
            sub_bruto = f"{formatar_moeda_br(bruto)} na semana"
            sub_abast = f"{tot_litros:.2f} L • Econ: {formatar_moeda_br(tot_econ)}" if tot_econ > 0 else f"{tot_litros:.2f} L abastecidos"
            sub_km = f"{kml_periodo:.1f} km/L em {round(tot_km, 1)} km" if kml_periodo > 0 else f"R$ {comb_est:.2f} em {round(tot_km, 1)} km"
            sub_liq = f"R$ {bruto:.2f} - R$ {abast_real:.2f}"

        elif p_tipo == "mes":
            t_filtro = [t for t in turnos if inicio_mes <= t["data"] <= fim_mes]
            a_filtro = [a for a in abastecimentos if inicio_mes <= a["data"] <= fim_mes]
            soma_turnos_mes = sum(t["ganho_bruto"] for t in t_filtro)
            if eh_mes_atual:
                bruto = total_mes_bruto if total_mes_bruto > soma_turnos_mes else soma_turnos_mes
            else:
                bruto = soma_turnos_mes
            abast_real = sum(a["valor_pago"] for a in a_filtro)
            tot_litros = sum(a["litros"] for a in a_filtro)
            tot_econ = sum(a["economia"] for a in a_filtro)
            tot_km = sum(t["km"] for t in t_filtro)
            tot_horas = sum(t["horas"] for t in t_filtro if t["status_turno"].upper() != "EM_ANDAMENTO")
            comb_est = sum(t["combustivel"] for t in t_filtro)
            consumo_km = round(abast_real / tot_km, 2) if (tot_km > 0 and abast_real > 0) else custo_km_global
            kml_periodo = round(tot_km / tot_litros, 2) if (tot_km > 0 and tot_litros > 0) else kml_global
            caixa_liquido = bruto - abast_real
            sub_bruto = f"{formatar_moeda_br(bruto)} em {mes_nome}"
            sub_abast = f"{tot_litros:.2f} L • Econ: {formatar_moeda_br(tot_econ)}" if tot_econ > 0 else f"{tot_litros:.2f} L abastecidos"
            sub_km = f"{kml_periodo:.1f} km/L em {round(tot_km, 1)} km" if kml_periodo > 0 else f"R$ {comb_est:.2f} em {round(tot_km, 1)} km"
            sub_liq = f"R$ {bruto:.2f} - R$ {abast_real:.2f}"

        else: # todos
            t_filtro = turnos
            a_filtro = abastecimentos
            bruto = total_mes_bruto
            abast_real = sum(a["valor_pago"] for a in a_filtro)
            tot_litros = sum(a["litros"] for a in a_filtro)
            tot_econ = sum(a["economia"] for a in a_filtro)
            tot_km = sum(t["km"] for t in t_filtro)
            tot_horas = sum(t["horas"] for t in t_filtro if t["status_turno"].upper() != "EM_ANDAMENTO")
            comb_est = sum(t["combustivel"] for t in t_filtro)
            consumo_km = round(abast_real / tot_km, 2) if (tot_km > 0 and abast_real > 0) else custo_km_global
            kml_periodo = round(tot_km / tot_litros, 2) if (tot_km > 0 and tot_litros > 0) else kml_global
            caixa_liquido = bruto - abast_real
            sub_bruto = "Acumulado Histórico"
            sub_abast = f"{tot_litros:.2f} L • Econ: {formatar_moeda_br(tot_econ)}" if tot_econ > 0 else f"{tot_litros:.2f} L abastecidos"
            sub_km = f"{kml_periodo:.1f} km/L • {round(tot_km, 1)} km" if kml_periodo > 0 else f"{round(tot_km, 1)} km registrados"
            sub_liq = "Bruto (-) Valor Pago Real"

        h_fechadas = round(tot_horas, 2)
        ganho_hora = round(bruto / h_fechadas, 2) if (h_fechadas > 0 and bruto > 0) else 0.0
        sub_horas = f"Ganho Médio: {formatar_moeda_br(ganho_hora)}/h" if ganho_hora > 0 else "Sem horas fechadas"

        return {
            "bruto": bruto,
            "abastecido_real": abast_real,
            "consumo_estimado_km": consumo_km,
            "km_por_litro": kml_periodo,
            "economia_total": tot_econ,
            "litros_total": round(tot_litros, 2),
            "caixa_liquido": caixa_liquido,
            "total_km": round(tot_km, 1),
            "total_horas": round(tot_horas, 1),
            "ganho_hora": ganho_hora,
            "ganho_hora_formatado": formatar_moeda_br(ganho_hora) + "/h" if ganho_hora > 0 else "--",
            "sub_horas": sub_horas,
            "combustivel_estimado_total": comb_est,
            "sub_bruto": sub_bruto,
            "sub_abast": sub_abast,
            "sub_km": sub_km,
            "sub_liq": sub_liq,
            "turnos_count": len(t_filtro)
        }

    periodos_dados = {
        "hoje": calcular_metricas("hoje"),
        "semana": calcular_metricas("semana"),
        "mes": calcular_metricas("mes"),
        "todos": calcular_metricas("todos")
    }

    return periodos_dados, abastecimentos


@app.get("/drive", response_class=HTMLResponse)
@app.get("/motorista", response_class=HTMLResponse)
@app.get("/oikos-drive", response_class=HTMLResponse)
async def pagina_motorista(
    request: Request,
    filtro: Optional[str] = "semana",
    mes: Optional[int] = Query(None),
    ano: Optional[int] = Query(None),
    periodo: Optional[str] = Query(None),
    ordem: Optional[str] = Query("crescente")
):
    conn = conectar_db()
    hoje = date.today()

    if periodo and "-" in str(periodo):
        try:
            parts = periodo.strip().split("-")
            ano = int(parts[0])
            mes = int(parts[1])
        except Exception:
            pass

    if ano is None:
        ano = hoje.year
    if mes is None or mes < 1 or mes > 12:
        mes = hoje.month

    MESES_PT = [
        "", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"
    ]
    mes_nome = MESES_PT[mes]

    if mes == 1:
        mes_ant, ano_ant = 12, ano - 1
    else:
        mes_ant, ano_ant = mes - 1, ano

    if mes == 12:
        mes_prox, ano_prox = 1, ano + 1
    else:
        mes_prox, ano_prox = mes + 1, ano

    eh_mes_atual = (ano == hoje.year and mes == hoje.month)

    # Regra: Na ausência de preferência, use data crescente.
    ordem_req = (ordem or "").strip().lower()
    eh_decrescente = (ordem_req in ("decrescente", "desc"))
    ordem_atual = "decrescente" if eh_decrescente else "crescente"

    # Início e fim do mês selecionado
    inicio_mes = f"{ano}-{mes:02d}-01"
    ultimo_dia = calendar.monthrange(ano, mes)[1]
    fim_mes = f"{ano}-{mes:02d}-{ultimo_dia:02d}"

    # Dropdown de seleção de mês/ano
    opcoes_periodo = []
    anos_disp = sorted(list({hoje.year - 1, hoje.year, ano, ano + 1}))
    for a in anos_disp:
        for m in range(1, 13):
            opcoes_periodo.append({
                "valor": f"{a}-{m:02d}",
                "label": f"{MESES_PT[m]} {a}",
                "mes": m,
                "ano": a,
                "selecionado": (a == ano and m == mes)
            })

    hoje_str = hoje.strftime("%Y-%m-%d")

    cur = conn.cursor()

    # Início e fim da semana estritamente de SEGUNDA a DOMINGO calculado de forma agnóstica via Python
    inicio_semana = (hoje - timedelta(days=hoje.weekday())).strftime("%Y-%m-%d")
    fim_semana = (hoje + timedelta(days=6 - hoje.weekday())).strftime("%Y-%m-%d")

    # Produção 99 consolidada oficial respeitando o mês de referência consultado
    dia_ref = min(hoje.day if eh_mes_atual else ultimo_dia, ultimo_dia)
    data_ref_drive = date(ano, mes, dia_ref)
    prod_99 = saldo_service.obter_producao_consolidada_99(conn, data_ref=data_ref_drive)
    total_mes_bruto = float(prod_99.get("total_mes_bruto", 0.0))
    marco_bruto = float(prod_99.get("marco", {}).get("faturamento_bruto", 0.0) if prod_99.get("marco") else 0.0)
    semana_bruto = float(prod_99.get("semana", {}).get("bruto", 0.0))
    recebido_online = float(prod_99.get("total_mes_online", 0.0))
    recebido_dinheiro = float(prod_99.get("total_mes_dinheiro", 0.0))

    # Obter saldos das contas para transferências rápidas
    res_saldo = saldo_service.calcular_saldo_consolidado(conn)
    contas_lista = res_saldo.get("contas", [])
    
    cart_conta = next((c for c in contas_lista if any(k in c["conta_nome"].lower() for k in ["dinheiro", "carteira"])), None)
    cart_saldo = float(cart_conta["saldo_atual"]) if cart_conta else 7.0

    app_99_conta = next((c for c in contas_lista if any(k in c["conta_nome"].lower() for k in ["99pay", "99 pay", "saldo 99"])), None)
    saldo_99_app = float(app_99_conta["saldo_atual"]) if app_99_conta else 0.0

    # Todos os turnos com todos os campos de controle operacional
    cur.execute("""
        SELECT id, data, horas, km, ganho_bruto, combustivel, observacao, periodo, plataforma,
               ganho_dinheiro_pix, ganho_online, hora_inicio, hora_fim, km_inicial, km_final,
               status_turno, status_conciliacao, created_at
        FROM turnos
        ORDER BY 
            CASE WHEN UPPER(COALESCE(status_turno, '')) IN ('EM_ANDAMENTO', 'PAUSADO') THEN 0 ELSE 1 END,
            data DESC, id DESC
    """)
    turnos_raw = cur.fetchall()

    turnos = []
    for r in turnos_raw:
        dt_str = str(r["data"])[:10]
        try:
            dt_fmt = datetime.datetime.strptime(dt_str, "%Y-%m-%d").strftime("%d/%m")
        except Exception:
            dt_fmt = dt_str

        h_val = round(float(r["horas"] or 0.0), 2)
        km_val = round(float(r["km"] or 0.0), 1)
        bruto_val = float(r["ganho_bruto"] or 0.0)
        comb_val = float(r["combustivel"] or 0.0)
        st_turno = str(r["status_turno"] or "encerrado").strip()
        st_upper = st_turno.upper()

        # Classificação de status & badges de integridade
        if st_upper == "EM_ANDAMENTO":
            st_turno_norm = "EM_ANDAMENTO"
            tag_codigo = "EM_ANDAMENTO"
            tag_label = "● Em Andamento"
            tag_badge = "bg-blue-50 dark:bg-blue-500/10 text-blue-700 dark:text-blue-400 border border-blue-200 dark:border-blue-500/20 animate-pulse font-bold"
        elif st_upper == "PAUSADO":
            st_turno_norm = "PAUSADO"
            tag_codigo = "PAUSADO"
            tag_label = "⏸️ Pausado"
            tag_badge = "bg-amber-50 dark:bg-amber-500/10 text-amber-700 dark:text-amber-400 border border-amber-200 dark:border-amber-500/20 animate-pulse font-bold"
        elif km_val <= 0:
            st_turno_norm = st_turno
            tag_codigo = "PENDENTE_KM"
            tag_label = "⚠️ Pendente KM"
            tag_badge = "bg-amber-50 dark:bg-amber-500/10 text-amber-700 dark:text-amber-400 border border-amber-200 dark:border-amber-500/20 font-bold"
        elif bruto_val <= 0:
            st_turno_norm = st_turno
            tag_codigo = "A_CONFIRMAR"
            tag_label = "⚠️ A Confirmar"
            tag_badge = "bg-purple-50 dark:bg-purple-500/10 text-purple-700 dark:text-purple-400 border border-purple-200 dark:border-purple-500/20 font-bold"
        else:
            st_turno_norm = st_turno
            tag_codigo = "CONCLUIDO"
            tag_label = "✓ Concluído"
            tag_badge = "bg-emerald-50 dark:bg-emerald-500/10 text-emerald-700 dark:text-emerald-400 border border-emerald-200 dark:border-emerald-500/20 font-bold"

        prod_hora = round(bruto_val / h_val, 2) if (h_val > 0 and bruto_val > 0) else 0.0

        turnos.append({
            "id": r["id"],
            "data": dt_str,
            "data_formatada": dt_fmt,
            "horas": h_val,
            "km": km_val,
            "ganho_bruto": bruto_val,
            "combustivel": comb_val,
            "observacao": r["observacao"] or "",
            "periodo": r["periodo"] or "Manhã",
            "plataforma": r["plataforma"] or "99",
            "ganho_dinheiro_pix": float(r["ganho_dinheiro_pix"] or 0.0),
            "ganho_online": float(r["ganho_online"] or 0.0),
            "hora_inicio": r["hora_inicio"] or "",
            "hora_fim": r["hora_fim"] or "",
            "km_inicial": float(r["km_inicial"]) if r["km_inicial"] is not None else None,
            "km_final": float(r["km_final"]) if r["km_final"] is not None else None,
            "status_turno": st_turno_norm,
            "status_conciliacao": r["status_conciliacao"] or "conciliado",
            "tag_codigo": tag_codigo,
            "tag_label": tag_label,
            "tag_badge": tag_badge,
            "prod_hora": prod_hora,
            "created_at": r["created_at"] or ""
        })

    # Detecta se há turno ativo rodando em tempo real (EM_ANDAMENTO ou PAUSADO)
    turno_ativo = next((t for t in turnos if t["status_turno"].upper() in ("EM_ANDAMENTO", "PAUSADO")), None)

    pausas_turno = []
    pausa_ativa = None
    total_segundos_pausa_anteriores = 0

    if turno_ativo:
        cur.execute("""
            CREATE TABLE IF NOT EXISTS turnos_pausas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                turno_id INTEGER NOT NULL,
                inicio_pausa TEXT NOT NULL,
                fim_pausa TEXT,
                duracao_minutos INTEGER DEFAULT 0,
                duracao_programada_minutos INTEGER DEFAULT 0,
                motivo TEXT NOT NULL,
                created_at TEXT,
                FOREIGN KEY (turno_id) REFERENCES turnos(id)
            )
        """)
        conn.commit()

        cur.execute("""
            SELECT id, inicio_pausa, fim_pausa, duracao_minutos, duracao_programada_minutos, motivo, created_at
            FROM turnos_pausas
            WHERE turno_id = ?
            ORDER BY id ASC
        """, (turno_ativo["id"],))
        rows_p = cur.fetchall()
        for rp in rows_p:
            p_dict = {
                "id": rp["id"],
                "inicio_pausa": rp["inicio_pausa"],
                "fim_pausa": rp["fim_pausa"],
                "duracao_minutos": int(rp["duracao_minutos"] or 0),
                "duracao_programada_minutos": int(rp["duracao_programada_minutos"] or 0),
                "motivo": rp["motivo"] or "Descanso",
                "created_at": rp["created_at"] or ""
            }
            pausas_turno.append(p_dict)
            if not p_dict["fim_pausa"]:
                pausa_ativa = p_dict
            else:
                total_segundos_pausa_anteriores += p_dict["duracao_minutos"] * 60

        turno_ativo["pausas"] = pausas_turno
        turno_ativo["pausa_ativa"] = pausa_ativa
        turno_ativo["total_minutos_pausa"] = total_segundos_pausa_anteriores // 60
        turno_ativo["total_segundos_pausa"] = total_segundos_pausa_anteriores

        # Formata hora de início com segundos para garantir timestamp ISO sem NaN
        h_ini_c = str(turno_ativo.get("hora_inicio") or "00:00").strip()
        if len(h_ini_c) == 5:
            h_ini_c += ":00"
        elif len(h_ini_c) == 4:
            h_ini_c = f"0{h_ini_c}:00"
        elif not h_ini_c:
            h_ini_c = "00:00:00"

        turno_ativo["hora_inicio_completa"] = h_ini_c
        turno_ativo["timestamp_inicio_iso"] = f"{turno_ativo.get('data')}T{h_ini_c}"
        turno_ativo["data_hora_inicio"] = f"{turno_ativo.get('data')}T{h_ini_c}"

    turno_ativo_json = json.dumps(turno_ativo, default=str) if turno_ativo else "null"

    # Indicadores e abastecimentos consolidados
    periodos_dados, abastecimentos = calcular_metricas_drive_consolidado(conn, turnos=turnos, ano=ano, mes=mes)

    filtro_ativo = filtro if filtro in periodos_dados else "semana"
    metricas_ativas = periodos_dados[filtro_ativo]

    # Foco de Hoje unificado para o Oikos Drive
    foco_hoje = obter_foco_hoje(conn, hoje_str)

    # Veículo associado ao Drive em Bens & Patrimônio (apenas se ativo)
    try:
        cur.execute("SELECT id, nome, valor_atual_estimado FROM bens WHERE is_veiculo_drive = 1 AND status = 'ativo' LIMIT 1")
        row_vb = cur.fetchone()
        veiculo_drive_bem = {
            "id": row_vb[0],
            "nome": row_vb[1],
            "valor_atual_estimado": float(row_vb[2] or 0.0)
        } if row_vb else None
    except Exception:
        veiculo_drive_bem = None

    conn.close()

    tpl_drive = "oikos_drive.html" if os.path.exists("templates/oikos_drive.html") else "motorista.html"

    return templates.TemplateResponse(
        request=request,
        name=tpl_drive,
        context={
            "filtro_ativo": filtro_ativo,
            "metricas": metricas_ativas,
            "periodos_dados": periodos_dados,
            "periodos_json": json.dumps(periodos_dados),
            "foco_hoje": foco_hoje,
            "veiculo_drive_bem": veiculo_drive_bem,
            "inicio_semana": inicio_semana,
            "fim_semana": fim_semana,
            "inicio_mes": inicio_mes,
            "fim_mes": fim_mes,
            "mes": mes,
            "ano": ano,
            "hoje_formatado": hoje.strftime("%d/%m/%Y"),
            "mes_nome": mes_nome,
            "mes_ant": mes_ant,
            "ano_ant": ano_ant,
            "mes_prox": mes_prox,
            "ano_prox": ano_prox,
            "eh_mes_atual": eh_mes_atual,
            "opcoes_periodo": opcoes_periodo,
            "total_mes_bruto": total_mes_bruto,
            "marco_bruto": marco_bruto,
            "semana_bruto": semana_bruto,
            "recebido_online": recebido_online,
            "recebido_dinheiro": recebido_dinheiro,
            "cart_saldo": cart_saldo,
            "saldo_99_app": saldo_99_app,
            "saldo_99pay": saldo_99_app,
            "turnos": turnos,
            "turno_ativo": turno_ativo,
            "turno_ativo_json": turno_ativo_json,
            "pausa_ativa": pausa_ativa,
            "abastecimentos": abastecimentos,
            "hoje_str": hoje_str,
            "active_tab": "drive"
        }
    )


@app.post("/motorista/turnos/salvar")
@app.post("/motorista/turnos/iniciar")
@app.post("/motorista/turnos/encerrar")
@app.post("/motorista/turnos/registrar")
@app.post("/motorista/turnos/manual")
@app.post("/motorista/turnos/editar")
@app.post("/api/turnos")
async def api_salvar_turno(
    data: Optional[str] = Form(None),
    hora_inicio: Optional[str] = Form(None),
    hora_fim: Optional[str] = Form(None),
    horas: Optional[Any] = Form(0.0),
    km_inicial: Optional[Any] = Form(None),
    km_final: Optional[Any] = Form(None),
    km: Optional[Any] = Form(None),
    ganho_online: Optional[Any] = Form(0.0),
    ganho_dinheiro_pix: Optional[Any] = Form(0.0),
    ganho_bruto: Optional[Any] = Form(None),
    combustivel: Optional[Any] = Form(None),
    observacao: Optional[str] = Form(""),
    periodo: Optional[str] = Form(None),
    status_turno: Optional[str] = Form(None),
    id: Optional[int] = Form(None)
):
    """
    Cria, inicia, edita ou encerra um turno operacional:
    - Se 'hora_fim' estiver vazio/nulo (e horas <= 0), salva o turno com status 'EM_ANDAMENTO' (turno aberto).
    - Se 'hora_fim' for informado no fechamento/edição, calcula as horas trabalhadas e salva como 'encerrado'.
    """
    conn = conectar_db()
    try:
        cur = conn.cursor()
        data_turno = str(data).strip() if (data and str(data).strip() != "") else date.today().strftime("%Y-%m-%d")

        # 1. Tratar Horários & Horas Trabalhadas
        h_ini_str = str(hora_inicio).strip() if (hora_inicio and str(hora_inicio).strip() != "") else None
        h_fim_str = str(hora_fim).strip() if (hora_fim and str(hora_fim).strip() != "") else None

        h_val = converter_valor_monetario(horas, default=0.0)

        if h_ini_str and h_fim_str:
            try:
                hi, mi = map(int, h_ini_str.split(":")[:2])
                hf, mf = map(int, h_fim_str.split(":")[:2])
                diff_m = (hf * 60 + mf) - (hi * 60 + mi)
                if diff_m < 0:
                    diff_m += 24 * 60  # virada de meia-noite
                h_val = round(diff_m / 60.0, 2)
            except Exception:
                pass
        elif not h_fim_str:
            # Se hora_fim não foi informada, trata como turno aberto se horas não tiver sido forçado
            if not status_turno or str(status_turno).upper() == "EM_ANDAMENTO":
                h_val = 0.0

        # Determinar status do turno (EM_ANDAMENTO vs encerrado)
        if status_turno and str(status_turno).strip().upper() == "EM_ANDAMENTO" and not h_fim_str:
            st_turno_db = "EM_ANDAMENTO"
        elif not h_fim_str and h_val <= 0:
            st_turno_db = "EM_ANDAMENTO"
        else:
            st_turno_db = "encerrado"

        # Auto-detecção de período
        periodo_val = str(periodo).strip() if (periodo and str(periodo).strip() != "") else None
        if not periodo_val:
            if h_ini_str:
                try:
                    h_int = int(h_ini_str.split(":")[0])
                    if 5 <= h_int < 12:
                        periodo_val = "Manhã"
                    elif 12 <= h_int < 18:
                        periodo_val = "Tarde"
                    else:
                        periodo_val = "Noite"
                except Exception:
                    periodo_val = "Manhã"
            else:
                periodo_val = "Manhã"

        # 2. Tratar Hodômetros & KM Rodados
        k_ini_val = converter_valor_monetario(km_inicial, default=-1.0)
        if k_ini_val < 0:
            k_ini_val = None

        k_fim_val = converter_valor_monetario(km_final, default=-1.0)
        if k_fim_val < 0:
            k_fim_val = None

        if k_ini_val is not None and k_fim_val is not None and k_fim_val >= k_ini_val:
            km_val = round(k_fim_val - k_ini_val, 1)
        elif km is not None and str(km).strip() != "" and converter_valor_monetario(km) > 0:
            km_val = round(converter_valor_monetario(km), 1)
        else:
            km_val = 0.0

        # 3. Tratar Ganhos (Faturamento Bruto travado: Online + Dinheiro)
        g_onl = converter_valor_monetario(ganho_online, default=0.0)
        g_din = converter_valor_monetario(ganho_dinheiro_pix, default=0.0)
        g_bruto = round(g_onl + g_din, 2) if (g_onl + g_din > 0) else converter_valor_monetario(ganho_bruto, default=0.0)

        # 4. Combustível estimado (R$ 0,38/km)
        if st_turno_db == "EM_ANDAMENTO":
            c_val = round(km_val * 0.38, 2) if km_val > 0 else 0.0
            st_conciliacao = "em_andamento"
        elif km_val > 0:
            c_val = round(km_val * 0.38, 2)
            st_conciliacao = "conciliado" if (g_bruto > 0 and h_val > 0) else "pendente"
        else:
            c_val = 0.0
            st_conciliacao = "pendente"

        if id and int(id) > 0:
            target_id = int(id)

            # Se o turno estiver sendo encerrado, fecha qualquer pausa em aberto
            if st_turno_db == "encerrado":
                agora_iso = datetime.datetime.now().isoformat()
                cur.execute("SELECT id, inicio_pausa FROM turnos_pausas WHERE turno_id = ? AND fim_pausa IS NULL", (target_id,))
                for pa in cur.fetchall():
                    try:
                        ini_p = datetime.datetime.fromisoformat(pa["inicio_pausa"])
                        dur_p = max(1, int((datetime.datetime.now() - ini_p).total_seconds() // 60))
                    except Exception:
                        dur_p = 0
                    cur.execute("UPDATE turnos_pausas SET fim_pausa = ?, duracao_minutos = ? WHERE id = ?", (agora_iso, dur_p, pa["id"]))

                # Desconta o total de minutos pausados do tempo trabalhado se houver horários
                if h_ini_str and h_fim_str:
                    cur.execute("SELECT SUM(duracao_minutos) FROM turnos_pausas WHERE turno_id = ?", (target_id,))
                    row_sum = cur.fetchone()
                    tot_p_min = int(row_sum[0]) if (row_sum and row_sum[0] is not None) else 0
                    diff_m_liq = max(0, diff_m - tot_p_min)
                    h_val = round(diff_m_liq / 60.0, 2)

            cur.execute("""
                UPDATE turnos
                SET data = ?, periodo = ?, hora_inicio = ?, hora_fim = ?, horas = ?,
                    km_inicial = ?, km_final = ?, km = ?, ganho_bruto = ?,
                    ganho_online = ?, ganho_dinheiro_pix = ?, combustivel = ?,
                    observacao = ?, status_turno = ?, status_conciliacao = ?
                WHERE id = ?
            """, (data_turno, periodo_val, h_ini_str, h_fim_str, h_val,
                  k_ini_val, k_fim_val, km_val, g_bruto, g_onl, g_din, c_val,
                  observacao or "", st_turno_db, st_conciliacao, id))
            conn.commit()
            if st_turno_db == "EM_ANDAMENTO":
                msg = f"Turno #{id} atualizado (Em Andamento)!"
            else:
                msg = f"Turno #{id} encerrado/atualizado com sucesso ({h_val}h)!"
            novo_id = id
        else:
            cur.execute("""
                INSERT INTO turnos (
                    data, periodo, hora_inicio, hora_fim, horas, km_inicial, km_final, km,
                    ganho_bruto, ganho_online, ganho_dinheiro_pix, combustivel, observacao,
                    plataforma, status_turno, status_conciliacao, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, '99', ?, ?, ?)
            """, (
                data_turno, periodo_val, h_ini_str, h_fim_str, h_val,
                k_ini_val, k_fim_val, km_val, g_bruto, g_onl, g_din,
                c_val, observacao or "", st_turno_db, st_conciliacao, datetime.datetime.now().isoformat()
            ))
            conn.commit()
            novo_id = cur.lastrowid
            if st_turno_db == "EM_ANDAMENTO":
                msg = f"Turno #{novo_id} iniciado às {h_ini_str or 'agora'} (Em Andamento)!"
            else:
                msg = f"Turno de {formatar_moeda_br(g_bruto)} ({h_val}h) registrado com sucesso!"

        # CONTABILIZAÇÃO FINANCEIRA SEGREGADA DOS GANHOS DO TURNO:
        # - Ganho Online (App) -> Destino: conta '99Pay'
        # - Ganho Dinheiro / Pix -> Destino: conta 'Dinheiro / Carteira' (bolso físico)
        cur.execute("SELECT id FROM contas_config WHERE nome IN ('99Pay', 'Saldo 99 (App)')")
        row_99 = cur.fetchone()
        if not row_99:
            cur.execute("""
                INSERT INTO contas_config (nome, tipo, cor, conta_pai_id, incluir_saldo_consolidado)
                VALUES ('99Pay', 'digital', '#f59e0b', NULL, 1)
            """)
            c_id_99 = cur.lastrowid
        else:
            c_id_99 = row_99[0]

        c_id_din = 2

        # 1. Sincroniza Ganho Online -> 99Pay
        cur.execute("SELECT id FROM transacoes WHERE turno_id = ? AND (conta_id = ? OR descricao LIKE '%Online%')", (novo_id, c_id_99))
        tr_onl = cur.fetchone()
        if g_onl > 0:
            desc_onl = f"Ganho Online 99Pay (Turno #{novo_id})"
            if tr_onl:
                cur.execute("""
                    UPDATE transacoes
                    SET data = ?, descricao = ?, valor = ?, tipo = 'receita', categoria = '99 / Chaves (Carlos)',
                        conta = '99Pay', conta_id = ?, pago = 1, afeta_saldo_bancario = 1
                    WHERE id = ?
                """, (data_turno, desc_onl, g_onl, c_id_99, tr_onl[0]))
            else:
                cur.execute("""
                    INSERT INTO transacoes (data, descricao, valor, tipo, categoria, conta, conta_id, pago, afeta_saldo_bancario, turno_id)
                    VALUES (?, ?, ?, 'receita', '99 / Chaves (Carlos)', '99Pay', ?, 1, 1, ?)
                """, (data_turno, desc_onl, g_onl, c_id_99, novo_id))
        else:
            if tr_onl:
                cur.execute("DELETE FROM transacoes WHERE id = ?", (tr_onl[0],))

        # 2. Sincroniza Ganho Dinheiro / Pix -> Dinheiro / Carteira
        cur.execute("SELECT id FROM transacoes WHERE turno_id = ? AND (conta_id = ? OR descricao LIKE '%Dinheiro%')", (novo_id, c_id_din))
        tr_din = cur.fetchone()
        if g_din > 0:
            desc_din = f"Ganho Dinheiro/Pix 99 (Turno #{novo_id})"
            if tr_din:
                cur.execute("""
                    UPDATE transacoes
                    SET data = ?, descricao = ?, valor = ?, tipo = 'receita', categoria = '99 / Chaves (Carlos)',
                        conta = 'Dinheiro / Carteira', conta_id = ?, pago = 1, afeta_saldo_bancario = 1
                    WHERE id = ?
                """, (data_turno, desc_din, g_din, c_id_din, tr_din[0]))
            else:
                cur.execute("""
                    INSERT INTO transacoes (data, descricao, valor, tipo, categoria, conta, conta_id, pago, afeta_saldo_bancario, turno_id)
                    VALUES (?, ?, ?, 'receita', '99 / Chaves (Carlos)', 'Dinheiro / Carteira', ?, 1, 1, ?)
                """, (data_turno, desc_din, g_din, c_id_din, novo_id))
        else:
            if tr_din:
                cur.execute("DELETE FROM transacoes WHERE id = ?", (tr_din[0],))

        conn.commit()

        if st_turno_db != "EM_ANDAMENTO" and km_val <= 0:
            msg += " (⚠️ Pendente KM)"

        return {
            "sucesso": True,
            "mensagem": msg,
            "id": novo_id,
            "dados": {
                "id": novo_id,
                "data": data_turno,
                "periodo": periodo_val,
                "hora_inicio": h_ini_str,
                "hora_fim": h_fim_str,
                "horas": h_val,
                "km_inicial": k_ini_val,
                "km_final": k_fim_val,
                "km": km_val,
                "ganho_online": g_onl,
                "ganho_dinheiro_pix": g_din,
                "ganho_bruto": g_bruto,
                "combustivel": c_val,
                "status_turno": st_turno_db,
                "status_conciliacao": st_conciliacao
            }
        }
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/motorista/turnos/excluir")
async def api_excluir_turno(id: int = Form(...)):
    """Remove um turno operacional e suas transações contábeis do banco financas_casa.db."""
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM transacoes WHERE turno_id = ?", (id,))
        cur.execute("DELETE FROM turnos WHERE id = ?", (id,))
        conn.commit()
        return {"sucesso": True, "mensagem": f"Turno #{id} excluído com sucesso!"}
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/turnos/pausar")
@app.post("/motorista/turnos/pausar")
async def api_pausar_turno(
    turno_id: int = Form(...),
    motivo: str = Form("Almoço"),
    duracao_programada: int = Form(0)
):
    """Registra o início de uma pausa programada ou livre para o turno ativo."""
    conn = conectar_db()
    try:
        cur = conn.cursor()
        agora_iso = datetime.datetime.now().isoformat()

        cur.execute("""
            CREATE TABLE IF NOT EXISTS turnos_pausas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                turno_id INTEGER NOT NULL,
                inicio_pausa TEXT NOT NULL,
                fim_pausa TEXT,
                duracao_minutos INTEGER DEFAULT 0,
                duracao_programada_minutos INTEGER DEFAULT 0,
                motivo TEXT NOT NULL,
                created_at TEXT,
                FOREIGN KEY (turno_id) REFERENCES turnos(id)
            )
        """)

        # Fecha pausas anteriores que ainda estivessem sem fim_pausa
        cur.execute("SELECT id, inicio_pausa FROM turnos_pausas WHERE turno_id = ? AND fim_pausa IS NULL", (turno_id,))
        for pa in cur.fetchall():
            try:
                ini_dt = datetime.datetime.fromisoformat(pa["inicio_pausa"])
                dur_m = max(1, int((datetime.datetime.now() - ini_dt).total_seconds() // 60))
            except Exception:
                dur_m = 0
            cur.execute("UPDATE turnos_pausas SET fim_pausa = ?, duracao_minutos = ? WHERE id = ?", (agora_iso, dur_m, pa["id"]))

        cur.execute("""
            INSERT INTO turnos_pausas (turno_id, inicio_pausa, duracao_programada_minutos, motivo, created_at)
            VALUES (?, ?, ?, ?, ?)
        """, (turno_id, agora_iso, duracao_programada, motivo, agora_iso))
        pausa_id = cur.lastrowid

        cur.execute("UPDATE turnos SET status_turno = 'PAUSADO' WHERE id = ?", (turno_id,))
        conn.commit()

        return {
            "success": True,
            "pausa_id": pausa_id,
            "turno_id": turno_id,
            "inicio_pausa": agora_iso,
            "motivo": motivo,
            "duracao_programada": duracao_programada,
            "mensagem": f"Pausa '{motivo}' iniciada com sucesso!"
        }
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"success": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/turnos/retomar")
@app.post("/motorista/turnos/retomar")
async def api_retomar_turno(turno_id: int = Form(...)):
    """Encerra a pausa ativa e retorna o status do turno para EM_ANDAMENTO."""
    conn = conectar_db()
    try:
        cur = conn.cursor()
        agora = datetime.datetime.now()
        agora_iso = agora.isoformat()

        cur.execute("""
            SELECT id, inicio_pausa FROM turnos_pausas
            WHERE turno_id = ? AND fim_pausa IS NULL
            ORDER BY id DESC LIMIT 1
        """, (turno_id,))
        p = cur.fetchone()
        duracao_efetiva = 0
        if p:
            try:
                ini = datetime.datetime.fromisoformat(p["inicio_pausa"])
                duracao_efetiva = max(1, int((agora - ini).total_seconds() // 60))
            except Exception:
                duracao_efetiva = 0
            cur.execute("UPDATE turnos_pausas SET fim_pausa = ?, duracao_minutos = ? WHERE id = ?", (agora_iso, duracao_efetiva, p["id"]))

        cur.execute("UPDATE turnos SET status_turno = 'EM_ANDAMENTO' WHERE id = ?", (turno_id,))
        conn.commit()

        return {
            "success": True,
            "turno_id": turno_id,
            "duracao_minutos": duracao_efetiva,
            "mensagem": f"Turno retomado! (Pausa durou {duracao_efetiva} min)"
        }
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"success": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/turnos/pausa/adicionar-tempo")
@app.post("/motorista/turnos/pausa/adicionar-tempo")
async def api_adicionar_tempo_pausa(
    turno_id: int = Form(...),
    minutos: int = Form(5)
):
    """Adiciona minutos à contagem regressiva da pausa ativa programada."""
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT id, duracao_programada_minutos FROM turnos_pausas
            WHERE turno_id = ? AND fim_pausa IS NULL
            ORDER BY id DESC LIMIT 1
        """, (turno_id,))
        p = cur.fetchone()
        if p:
            nova_duracao = int(p["duracao_programada_minutos"] or 0) + minutos
            cur.execute("UPDATE turnos_pausas SET duracao_programada_minutos = ? WHERE id = ?", (nova_duracao, p["id"]))
            conn.commit()
            return {"success": True, "duracao_programada": nova_duracao, "mensagem": f"+{minutos} min adicionados à pausa!"}
        return {"success": False, "erro": "Nenhuma pausa ativa encontrada."}
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"success": False, "erro": str(e)})
    finally:
        conn.close()



@app.post("/api/drive/abastecimentos/{abastecimento_id}")
@app.put("/api/drive/abastecimentos/{abastecimento_id}")
@app.post("/api/drive/abastecimentos/{abastecimento_id}/editar")
async def api_drive_abastecimento_editar(request: Request, abastecimento_id: int):
    """Edita um abastecimento real (Drivvo) e atualiza a transação financeira vinculada."""
    conn = conectar_db()
    try:
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            data = await request.json()
        else:
            form = await request.form()
            data = dict(form)

        cur = conn.cursor()
        cur.execute("SELECT * FROM veiculo_abastecimentos WHERE id = ?", (abastecimento_id,))
        row = cur.fetchone()
        if not row:
            return JSONResponse(status_code=404, content={"sucesso": False, "erro": "Abastecimento não encontrado."})

        data_raw = str(data.get("data") or row["data"] or "").strip()[:10]
        if not data_raw:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Data do abastecimento é obrigatória."})

        comb_nome = str(data.get("combustivel") or row["combustivel"] or "Etanol").strip()
        posto_nome = str(data.get("posto") or row["posto"] or "Posto de Combustível").strip()
        obs_txt = str(data.get("observacao") if data.get("observacao") is not None else (row["observacao"] or "")).strip()

        try:
            val_pago = converter_valor_monetario(data.get("valor_pago"))
        except Exception:
            val_pago = float(row["valor_pago"] or 0.0)

        try:
            lits = converter_valor_monetario(data.get("litros"))
        except Exception:
            lits = float(row["litros"] or 0.0)

        if val_pago <= 0 or lits <= 0:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Valor pago real e litros devem ser maiores que zero."})

        raw_bomba = data.get("valor_bomba") or data.get("valor_bruto")
        try:
            val_bomba = converter_valor_monetario(raw_bomba) if raw_bomba else 0.0
        except Exception:
            val_bomba = 0.0

        try:
            desc_in = converter_valor_monetario(data.get("desconto")) if data.get("desconto") else 0.0
        except Exception:
            desc_in = 0.0

        raw_app = data.get("app_desconto") or data.get("origem_desconto")
        app_nome = str(raw_app).strip() if (raw_app and str(raw_app).strip() != "") else (row["app_desconto"] or "Nenhum")

        if desc_in > 0 and val_bomba <= val_pago:
            desc_val = desc_in
            val_bomba = round(val_pago + desc_val, 2)
        elif val_bomba >= val_pago and val_bomba > 0:
            desc_val = round(max(0.0, val_bomba - val_pago), 2)
        else:
            desc_val = round(max(0.0, desc_in), 2)
            val_bomba = round(val_pago + desc_val, 2)

        pct_economia = round((desc_val / val_bomba) * 100.0, 1) if (val_bomba > 0 and desc_val > 0) else 0.0
        calc_preco = round(val_pago / lits, 3)

        raw_conta = data.get("conta") or data.get("conta_pagamento") or row["conta"] or "Mercado Pago"
        conta_nome = str(raw_conta).strip()
        if "mercado" in conta_nome.lower():
            conta_id = 1
            conta_nome = "Mercado Pago"
        elif "99" in conta_nome.lower():
            conta_id = 1779
            conta_nome = "99Pay"
        elif "dinheiro" in conta_nome.lower() or "carteira" in conta_nome.lower():
            conta_id = 2
            conta_nome = "Dinheiro / Carteira"
        else:
            conta_id = row["conta_id"] or 1

        try:
            hodo_val = float(data.get("hodometro") if data.get("hodometro") is not None else (row["hodometro"] or 0.0))
        except (TypeError, ValueError):
            hodo_val = 0.0

        # Tratar divisão de pagamento (Split)
        raw_split = data.get("split_pagamento")
        eh_split = str(raw_split).strip().lower() in ("1", "true", "on", "yes")

        c2_raw = data.get("conta_2")
        c2_id, c2_nome = resolver_conta_bancaria(conn, c2_raw) if (eh_split and c2_raw) else (None, "")
        
        if eh_split:
            try:
                val_pago_1 = converter_valor_monetario(data.get("valor_pago_1"))
            except Exception:
                val_pago_1 = round(val_pago / 2.0, 2)
            try:
                val_pago_2 = converter_valor_monetario(data.get("valor_pago_2"))
            except Exception:
                val_pago_2 = round(val_pago - val_pago_1, 2)

            if val_pago_1 <= 0 or val_pago_2 <= 0:
                return JSONResponse(status_code=400, content={"sucesso": False, "erro": "No pagamento dividido, os valores de ambas as contas devem ser maiores que zero."})
            if round(val_pago_1 + val_pago_2, 2) != round(val_pago, 2):
                return JSONResponse(status_code=400, content={"sucesso": False, "erro": f"A soma das duas contas (R$ {val_pago_1:.2f} + R$ {val_pago_2:.2f} = R$ {val_pago_1+val_pago_2:.2f}) não confere com o total pago (R$ {val_pago:.2f})."})
        else:
            val_pago_1 = val_pago
            val_pago_2 = 0.0
            c2_nome = ""
            c2_id = None

        trans_id = row["transacao_id"]
        trans_2_id = row["transacao_2_id"] if "transacao_2_id" in row.keys() else None

        motivo_desc = f"Economia via {app_nome}" if desc_val > 0 else ""

        # Sincronização da Transação 1
        if not trans_id:
            cur.execute("""
                SELECT id FROM transacoes 
                WHERE tipo = 'despesa' 
                  AND categoria = 'Combustível (Trabalho)' 
                  AND (data = ? OR data = ?)
                LIMIT 1
            """, (str(row["data"])[:10], data_raw))
            r_t = cur.fetchone()
            if r_t:
                trans_id = r_t[0]

        desc_trans_1 = f"Abastecimento - {comb_nome}" + (f" (1/2 via {conta_nome})" if eh_split else "")
        val_tr_1 = val_pago_1 if eh_split else val_pago

        if trans_id:
            cur.execute("""
                UPDATE transacoes
                SET data = ?, descricao = ?, valor = ?, categoria = 'Veículo (Trabalho)', subcategoria = 'Combustível',
                    conta = ?, conta_id = ?, desconto = ?, motivo_ajuste = ?, status_rateio = ?
                WHERE id = ?
            """, (data_raw, desc_trans_1, val_tr_1, conta_nome, conta_id, desc_val, motivo_desc, ('split_1' if eh_split else None), trans_id))
        else:
            cur.execute("""
                INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, desconto, motivo_ajuste, status_rateio)
                VALUES (?, ?, ?, 'despesa', 'Veículo (Trabalho)', 'Combustível', ?, ?, 1, 1, ?, ?, ?)
            """, (data_raw, desc_trans_1, val_tr_1, conta_nome, conta_id, desc_val, motivo_desc, ('split_1' if eh_split else None)))
            trans_id = cur.lastrowid

        # Sincronização da Transação 2
        if eh_split:
            desc_trans_2 = f"Abastecimento - {comb_nome} (2/2 via {c2_nome})"
            if trans_2_id:
                cur.execute("""
                    UPDATE transacoes
                    SET data = ?, descricao = ?, valor = ?, categoria = 'Veículo (Trabalho)', subcategoria = 'Combustível',
                        conta = ?, conta_id = ?, desconto = 0, motivo_ajuste = ?, status_rateio = 'split_2'
                    WHERE id = ?
                """, (data_raw, desc_trans_2, val_pago_2, c2_nome, c2_id, motivo_desc, trans_2_id))
            else:
                cur.execute("""
                    INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, desconto, motivo_ajuste, status_rateio)
                    VALUES (?, ?, ?, 'despesa', 'Veículo (Trabalho)', 'Combustível', ?, ?, 1, 1, 0, ?, 'split_2')
                """, (data_raw, desc_trans_2, val_pago_2, c2_nome, c2_id, motivo_desc))
                trans_2_id = cur.lastrowid
        else:
            # Se deixou de ser split, remove transação 2 se existia
            if trans_2_id:
                cur.execute("DELETE FROM transacoes WHERE id = ?", (trans_2_id,))
                trans_2_id = None

        cur.execute("""
            UPDATE veiculo_abastecimentos
            SET data = ?, hodometro = ?, combustivel = ?, litros = ?, preco_litro = ?,
                valor_bruto = ?, desconto = ?, valor_pago = ?, conta = ?, conta_id = ?,
                posto = ?, observacao = ?, app_desconto = ?,
                split_pagamento = ?, conta_2 = ?, conta_2_id = ?, valor_pago_1 = ?, valor_pago_2 = ?,
                transacao_id = ?, transacao_2_id = ?
            WHERE id = ?
        """, (data_raw, hodo_val, comb_nome, lits, calc_preco, val_bomba,
              desc_val, val_pago, conta_nome, conta_id, posto_nome, obs_txt,
              app_nome, (1 if eh_split else 0), (c2_nome if eh_split else None), (c2_id if eh_split else None),
              val_pago_1, val_pago_2, trans_id, trans_2_id, abastecimento_id))

        conn.commit()

        periodos_dados, _ = calcular_metricas_drive_consolidado(conn)
        dt_fmt = datetime.datetime.strptime(data_raw, "%Y-%m-%d").strftime("%d/%m")

        if eh_split and c2_nome:
            conta_label = f"{conta_nome} ({formatar_moeda_br(val_pago_1)}) + {c2_nome} ({formatar_moeda_br(val_pago_2)})"
        else:
            conta_label = conta_nome

        return JSONResponse({
            "sucesso": True,
            "mensagem": f"Abastecimento de {formatar_moeda_br(val_pago)} ({lits:.2f}L a R$ {calc_preco:.3f}/L) atualizado com sucesso!",
            "abastecimento": {
                "id": abastecimento_id,
                "data": data_raw,
                "data_formatada": dt_fmt,
                "posto": posto_nome,
                "combustivel": comb_nome,
                "litros": lits,
                "preco_litro": calc_preco,
                "preco_bomba_litro": round(val_bomba / lits, 3) if lits > 0 else calc_preco,
                "valor_bomba": val_bomba,
                "valor_pago": val_pago,
                "economia": desc_val,
                "pct_economia": pct_economia,
                "app_desconto": app_nome,
                "conta": conta_nome,
                "conta_label": conta_label,
                "split_pagamento": 1 if eh_split else 0,
                "conta_2": c2_nome,
                "conta_2_id": c2_id,
                "valor_pago_1": val_pago_1,
                "valor_pago_2": val_pago_2,
                "transacao_id": trans_id,
                "transacao_2_id": trans_2_id,
                "hodometro": hodo_val,
                "observacao": obs_txt
            },
            "periodos_dados": periodos_dados
        })
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/drive/abastecimentos/{abastecimento_id}/excluir")
@app.delete("/api/drive/abastecimentos/{abastecimento_id}")
async def api_drive_abastecimento_excluir(request: Request, abastecimento_id: int):
    """Exclui um abastecimento e sua respectiva transação financeira."""
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT transacao_id, transacao_2_id, data, valor_pago FROM veiculo_abastecimentos WHERE id = ?", (abastecimento_id,))
        row = cur.fetchone()
        if not row:
            return JSONResponse(status_code=404, content={"sucesso": False, "erro": "Abastecimento não encontrado."})

        trans_id = row["transacao_id"]
        trans_2_id = row["transacao_2_id"] if "transacao_2_id" in row.keys() else None
        dt_antiga = str(row["data"])[:10]
        val_antigo = float(row["valor_pago"] or 0.0)

        cur.execute("DELETE FROM veiculo_abastecimentos WHERE id = ?", (abastecimento_id,))

        if not trans_id:
            cur.execute("""
                SELECT id FROM transacoes 
                WHERE tipo = 'despesa' 
                  AND categoria = 'Combustível (Trabalho)' 
                  AND data = ?
                  AND valor = ?
                LIMIT 1
            """, (dt_antiga, val_antigo))
            r_t = cur.fetchone()
            if r_t:
                trans_id = r_t[0]

        if trans_id:
            cur.execute("DELETE FROM transacoes WHERE id = ?", (trans_id,))
        if trans_2_id:
            cur.execute("DELETE FROM transacoes WHERE id = ?", (trans_2_id,))

        conn.commit()

        periodos_dados, _ = calcular_metricas_drive_consolidado(conn)
        return JSONResponse({
            "sucesso": True,
            "mensagem": "Abastecimento excluído com sucesso!",
            "periodos_dados": periodos_dados
        })
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()

@app.post("/motorista/abastecer")
@app.post("/api/abastecer")
async def api_motorista_abastecer(
    data: str = Form(...),
    valor_pago: Any = Form(...),
    litros: Any = Form(...),
    valor_bomba: Optional[Any] = Form(None),
    valor_bruto: Optional[Any] = Form(None),
    app_desconto: Optional[str] = Form(None),
    origem_desconto: Optional[str] = Form(None),
    preco_litro: Optional[Any] = Form(None),
    combustivel: Optional[str] = Form("Etanol"),
    posto: Optional[str] = Form("Posto de Combustível"),
    hodometro: Optional[Any] = Form(None),
    conta: Optional[str] = Form(None),
    conta_pagamento: Optional[str] = Form(None),
    desconto: Optional[Any] = Form(0.0),
    tanque_cheio: Optional[int] = Form(0),
    observacao: Optional[str] = Form(""),
    split_pagamento: Optional[Any] = Form(0),
    conta_2: Optional[str] = Form(None),
    valor_pago_1: Optional[Any] = Form(None),
    valor_pago_2: Optional[Any] = Form(None)
):
    """
    Registra abastecimento real do veículo e gera transação de saída:
    - Economia = Valor da Bomba - Valor Pago Real
    - Preço Real por Litro = Valor Pago Real / Litros
    - Débito financeiro na conta selecionada = estritamente o Valor Pago Real
    """
    val_pago = converter_valor_monetario(valor_pago)
    lits = converter_valor_monetario(litros)

    if val_pago <= 0 or lits <= 0:
        raise HTTPException(status_code=400, detail="Valor pago real e litros abastecidos devem ser maiores que zero.")

    # Tratar Valor Total da Bomba e Economia (Valor da Bomba - Valor Pago Real)
    raw_bomba = valor_bomba if (valor_bomba is not None and not hasattr(valor_bomba, 'default')) else valor_bruto
    try:
        val_bomba = round(float(raw_bomba), 2) if (raw_bomba is not None and not hasattr(raw_bomba, 'default') and str(raw_bomba).strip() != "") else 0.0
    except (TypeError, ValueError):
        val_bomba = 0.0

    try:
        desc_in = round(float(desconto), 2) if (desconto is not None and not hasattr(desconto, 'default')) else 0.0
    except (TypeError, ValueError):
        desc_in = 0.0

    raw_app = app_desconto if (app_desconto and not hasattr(app_desconto, 'default')) else origem_desconto
    app_nome = str(raw_app).strip() if (raw_app and not hasattr(raw_app, 'default') and str(raw_app).strip() != "") else "Nenhum"

    if desc_in > 0 and ("soutag" in app_nome.lower() or "soutag" in str(origem_desconto or '').lower()):
        desc_val = desc_in
        val_bomba = round(val_pago + desc_val, 2)
    elif val_bomba >= val_pago and val_bomba > 0:
        desc_val = round(max(0.0, val_bomba - val_pago), 2)
    else:
        desc_val = round(max(0.0, desc_in), 2)
        val_bomba = round(val_pago + desc_val, 2)

    pct_economia = round((desc_val / val_bomba) * 100.0, 1) if (val_bomba > 0 and desc_val > 0) else 0.0

    # Preço Real por Litro = Valor Pago Real / Litros
    calc_preco = round(val_pago / lits, 3)

    if desc_val > 0 and app_nome == "Nenhum":
        app_nome = "Posto / Outro"

    raw_conta = conta if (conta and not hasattr(conta, 'default')) else conta_pagamento
    conta_nome = str(raw_conta).strip() if (raw_conta and not hasattr(raw_conta, 'default') and str(raw_conta).strip() != "") else "Mercado Pago"
    if "Mercado" in conta_nome:
        conta_id = 1
        conta_nome = "Mercado Pago"
    elif "99" in conta_nome:
        conta_id = 1779
        conta_nome = "99Pay"
    else:
        conta_id = 2
        conta_nome = "Dinheiro / Carteira"

    try:
        hodo_val = float(hodometro) if (hodometro is not None and not hasattr(hodometro, 'default')) else 0.0
    except (TypeError, ValueError):
        hodo_val = 0.0

    try:
        tq_cheio = int(tanque_cheio) if (tanque_cheio is not None and not hasattr(tanque_cheio, 'default')) else 0
    except (TypeError, ValueError):
        tq_cheio = 0

    comb_nome = str(combustivel) if (combustivel and not hasattr(combustivel, 'default')) else "Etanol"
    posto_nome = str(posto) if (posto and not hasattr(posto, 'default')) else "Posto de Combustível"
    obs_txt = str(observacao) if (observacao and not hasattr(observacao, 'default')) else ""

    badge_economia = f"Economia de {formatar_moeda_br(desc_val)} ({pct_economia:.1f}%) via {app_nome}" if desc_val > 0 else ""
    if badge_economia and badge_economia not in obs_txt:
        obs_txt = f"{badge_economia}" + (f" • {obs_txt}" if obs_txt else "")

    data_raw_str = str(data).strip()
    data_iso = data_raw_str[:10]

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("PRAGMA table_info(veiculo_abastecimentos)")
        cols_ab = [c[1] if isinstance(c, tuple) else c["name"] for c in cur.fetchall()]
        if "app_desconto" not in cols_ab:
            cur.execute("ALTER TABLE veiculo_abastecimentos ADD COLUMN app_desconto TEXT DEFAULT 'Nenhum'")
            conn.commit()

        # Tratar divisão de pagamento (Split)
        eh_split = str(split_pagamento).strip().lower() in ("1", "true", "on", "yes")
        motivo_desc = f"Economia via {app_nome}" if desc_val > 0 else ""

        if eh_split:
            try:
                v1 = converter_valor_monetario(valor_pago_1)
            except Exception:
                v1 = round(val_pago / 2.0, 2)
            try:
                v2 = converter_valor_monetario(valor_pago_2)
            except Exception:
                v2 = round(val_pago - v1, 2)

            if v1 <= 0 or v2 <= 0:
                raise HTTPException(status_code=400, detail="No pagamento dividido, os valores de ambas as contas devem ser maiores que zero.")
            if round(v1 + v2, 2) != round(val_pago, 2):
                raise HTTPException(status_code=400, detail=f"A soma das duas contas (R$ {v1:.2f} + R$ {v2:.2f} = R$ {v1+v2:.2f}) não confere com o total pago (R$ {val_pago:.2f}).")

            cid_1, cnome_1 = resolver_conta_bancaria(conn, conta_nome)
            cid_2, cnome_2 = resolver_conta_bancaria(conn, conta_2 or "Dinheiro / Carteira")

            # 1. Registrar 2 movimentações de saída vinculadas
            desc_trans_1 = f"Abastecimento - {comb_nome} (1/2 via {cnome_1})"
            cur.execute("""
                INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, desconto, motivo_ajuste, status_rateio)
                VALUES (?, ?, ?, 'despesa', 'Veículo (Trabalho)', 'Combustível', ?, ?, 1, 1, ?, ?, 'split_1')
            """, (data_iso, desc_trans_1, v1, cnome_1, cid_1, desc_val, motivo_desc))
            trans_id = cur.lastrowid

            desc_trans_2 = f"Abastecimento - {comb_nome} (2/2 via {cnome_2})"
            cur.execute("""
                INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, desconto, motivo_ajuste, status_rateio)
                VALUES (?, ?, ?, 'despesa', 'Veículo (Trabalho)', 'Combustível', ?, ?, 1, 1, 0, ?, 'split_2')
            """, (data_iso, desc_trans_2, v2, cnome_2, cid_2, motivo_desc))
            trans_2_id = cur.lastrowid

            # 2. Registrar exatamente 1 registro no Drive com as litragens e consumo únicos
            cur.execute("""
                INSERT INTO veiculo_abastecimentos (
                    data, hodometro, combustivel, litros, preco_litro, valor_bruto,
                    desconto, valor_pago, conta, conta_id, tanque_cheio, posto,
                    observacao, transacao_id, app_desconto, split_pagamento,
                    conta_2, conta_2_id, valor_pago_1, valor_pago_2, transacao_2_id, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?, ?, ?, ?, datetime('now'))
            """, (data_raw_str, hodo_val, comb_nome, lits, calc_preco, val_bomba,
                  desc_val, val_pago, cnome_1, cid_1, tq_cheio,
                  posto_nome, obs_txt, trans_id, app_nome, cnome_2, cid_2, v1, v2, trans_2_id))
        else:
            cid_1, cnome_1 = resolver_conta_bancaria(conn, conta_nome)
            desc_trans = f"Abastecimento - {comb_nome}"
            cur.execute("""
                INSERT INTO transacoes (data, descricao, valor, tipo, categoria, subcategoria, conta, conta_id, pago, afeta_saldo_bancario, desconto, motivo_ajuste)
                VALUES (?, ?, ?, 'despesa', 'Veículo (Trabalho)', 'Combustível', ?, ?, 1, 1, ?, ?)
            """, (data_iso, desc_trans, val_pago, cnome_1, cid_1, desc_val, motivo_desc))
            trans_id = cur.lastrowid

            cur.execute("""
                INSERT INTO veiculo_abastecimentos (
                    data, hodometro, combustivel, litros, preco_litro, valor_bruto,
                    desconto, valor_pago, conta, conta_id, tanque_cheio, posto,
                    observacao, transacao_id, app_desconto, split_pagamento,
                    conta_2, conta_2_id, valor_pago_1, valor_pago_2, transacao_2_id, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0, NULL, NULL, ?, 0.0, NULL, datetime('now'))
            """, (data_raw_str, hodo_val, comb_nome, lits, calc_preco, val_bomba,
                  desc_val, val_pago, cnome_1, cid_1, tq_cheio,
                  posto_nome, obs_txt, trans_id, app_nome, val_pago))

        conn.commit()
        msg_extra = f" • {badge_economia}" if badge_economia else ""
        return {
            "sucesso": True,
            "mensagem": f"Abastecimento de {formatar_moeda_br(val_pago)} ({lits:.2f}L a R$ {calc_preco:.3f}/L){msg_extra} registrado com sucesso!",
            "economia": desc_val,
            "pct_economia": pct_economia,
            "preco_real_litro": calc_preco,
            "app_desconto": app_nome,
            "economia_badge": badge_economia
        }
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/motorista/transferir-99-mp")
async def api_transferir_99_mp(
    valor: float = Form(...),
    data: Optional[str] = Form(None),
    observacao: Optional[str] = Form("Repasse de corridas online 99 para Mercado Pago")
):
    """Transfere saldo acumulado de corridas online retidas no App 99 para o Mercado Pago."""
    try:
        val_trans = float(valor)
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="Valor deve ser numérico.")

    if val_trans <= 0:
        raise HTTPException(status_code=400, detail="Valor deve ser maior que zero.")

    data_trans = str(data) if (data and not hasattr(data, 'default')) else date.today().strftime("%Y-%m-%d")
    obs_txt = str(observacao) if (observacao and not hasattr(observacao, 'default')) else "Transferência 99Pay → Mercado Pago"

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id FROM contas_config WHERE nome IN ('99Pay', 'Saldo 99 (App)')")
        row_99 = cur.fetchone()
        if not row_99:
            cur.execute("""
                INSERT INTO contas_config (nome, tipo, cor, conta_pai_id, incluir_saldo_consolidado)
                VALUES ('99Pay', 'digital', '#f59e0b', NULL, 1)
            """)
            c_id_99 = cur.lastrowid
        else:
            c_id_99 = row_99[0]

        # Transferência: sai de 99Pay (conta_id=c_id_99) e entra no Mercado Pago (conta_destino_id=1)
        cur.execute("""
            INSERT INTO transacoes (
                data, descricao, valor, tipo, categoria, conta, conta_id,
                conta_destino_id, pago, afeta_saldo_bancario
            ) VALUES (?, ?, ?, 'transferencia', 'Transferência Entre Contas', '99Pay', ?, 1, 1, 1)
        """, (data_trans, obs_txt, val_trans, c_id_99))
        conn.commit()
        return {"sucesso": True, "mensagem": f"Transferência de {formatar_moeda_br(val_trans)} da 99Pay para o Mercado Pago realizada com sucesso!"}
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/motorista/transferir-dinheiro-mp")
async def api_transferir_dinheiro_mp(
    valor: float = Form(...),
    data: Optional[str] = Form(None),
    observacao: Optional[str] = Form("Depósito de corridas em dinheiro no Mercado Pago")
):
    """Transfere rapidamente dinheiro físico das corridas da Carteira para o Mercado Pago."""
    try:
        val_trans = float(valor)
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="Valor deve ser numérico.")

    if val_trans <= 0:
        raise HTTPException(status_code=400, detail="Valor deve ser maior que zero.")

    data_trans = str(data) if (data and not hasattr(data, 'default')) else date.today().strftime("%Y-%m-%d")
    obs_txt = str(observacao) if (observacao and not hasattr(observacao, 'default')) else "Depósito Dinheiro Corridas → MP"

    conn = conectar_db()
    try:
        cur = conn.cursor()
        # Transferência: sai da Carteira (conta_id=2) e entra no Mercado Pago (conta_destino_id=1)
        cur.execute("""
            INSERT INTO transacoes (
                data, descricao, valor, tipo, categoria, conta, conta_id,
                conta_destino_id, pago, afeta_saldo_bancario
            ) VALUES (?, ?, ?, 'transferencia', 'Transferência Entre Contas', 'Dinheiro / Carteira', 2, 1, 1, 1)
        """, (data_trans, obs_txt, val_trans))
        conn.commit()
        return {"sucesso": True, "mensagem": f"Transferência de {formatar_moeda_br(val_trans)} para o Mercado Pago realizada com sucesso!"}
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/motorista/manutencao")
async def api_motorista_manutencao(
    data: str = Form(...),
    tipo: str = Form(...),
    descricao: str = Form(...),
    valor: float = Form(...),
    km_atual: Optional[float] = Form(0.0),
    proxima_troca_km: Optional[float] = Form(None),
    conta: Optional[str] = Form("Mercado Pago"),
    observacao: Optional[str] = Form("")
):
    """Registra manutenção veicular na frota e cria despesa correspondente."""
    try:
        val_manut = float(valor)
    except (TypeError, ValueError):
        raise HTTPException(status_code=400, detail="Valor deve ser numérico.")

    if val_manut <= 0:
        raise HTTPException(status_code=400, detail="Valor deve ser maior que zero.")

    try:
        km_val = float(km_atual) if (km_atual is not None and not hasattr(km_atual, 'default')) else 0.0
    except (TypeError, ValueError):
        km_val = 0.0

    try:
        prox_km = float(proxima_troca_km) if (proxima_troca_km is not None and not hasattr(proxima_troca_km, 'default')) else None
    except (TypeError, ValueError):
        prox_km = None

    conta_nome = str(conta) if (conta and not hasattr(conta, 'default')) else "Mercado Pago"
    conta_id = 1 if "Mercado" in conta_nome else 2
    tipo_nome = str(tipo) if (tipo and not hasattr(tipo, 'default')) else "Manutenção"
    desc_nome = str(descricao) if (descricao and not hasattr(descricao, 'default')) else "Manutenção Veículo"
    obs_txt = str(observacao) if (observacao and not hasattr(observacao, 'default')) else ""

    conn = conectar_db()
    try:
        cur = conn.cursor()
        # 1. Registrar em despesas_veiculo
        cur.execute("""
            INSERT INTO despesas_veiculo (
                data, tipo, descricao, valor, km_atual, proxima_troca_km, conta, observacao
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (str(data), tipo_nome, desc_nome.strip(), val_manut, km_val, prox_km, conta_nome, obs_txt))

        # 2. Registrar em transacoes
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, conta, conta_id, pago, afeta_saldo_bancario)
            VALUES (?, ?, ?, 'despesa', 'Manutenção Veículo', ?, ?, 1, 1)
        """, (str(data), f"Manutenção: {desc_nome.strip()}", val_manut, conta_nome, conta_id))

        conn.commit()
        return {"sucesso": True, "mensagem": f"Manutenção '{desc_nome}' de {formatar_moeda_br(val_manut)} registrada com sucesso!"}
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


# =============================================================================
# ROTAS: MISSÕES & METAS
# =============================================================================

@app.get("/missoes", response_class=HTMLResponse)
async def pagina_missoes(request: Request):
    conn = conectar_db()
    hoje = date.today()
    mes_ano = f"{hoje.year}-{hoje.month:02d}"

    try:
        missao = planejamento_service.obter_missao_ativa_semana(conn, mes_ano=mes_ano, data_referencia=hoje)
    except Exception:
        missao = {"tem_missao": False}

    try:
        opcoes = planejamento_service.obter_opcoes_missoes_semana(conn, mes_ano=mes_ano)
    except Exception:
        opcoes = []

    conn.close()

    return templates.TemplateResponse(
        request=request,
        name="missoes.html",
        context={
            "missao": missao,
            "opcoes": opcoes,
            "active_tab": "missoes"
        }
    )


@app.post("/api/missoes/definir")
@app.post("/missoes/definir")
@app.post("/api/missoes/remover")
@app.post("/missoes/remover")
async def api_definir_missao(request: Request, transacao_id: Optional[int] = Form(None)):
    """Define ou remove/troca a obrigação selecionada como Missão Ativa da Semana."""
    conn = conectar_db()
    try:
        tid = transacao_id
        if tid is None:
            content_type = request.headers.get("content-type", "")
            if "application/json" in content_type:
                try:
                    payload = await request.json()
                    tid = int(payload.get("transacao_id") or 0)
                except Exception:
                    tid = 0
            else:
                try:
                    form = await request.form()
                    tid = int(form.get("transacao_id") or 0)
                except Exception:
                    tid = 0
        if request.url.path.endswith("/remover"):
            tid = 0

        hoje = date.today()
        mes_ano = f"{hoje.year}-{hoje.month:02d}"
        ok, msg = planejamento_service.definir_missao_ativa_semana(conn, transacao_id=tid, mes_ano=mes_ano)
        if ok:
            return {"sucesso": True, "mensagem": msg, "transacao_id": tid}
        else:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": msg})
    finally:
        conn.close()


@app.post("/api/cofrinhos/{cofrinho_id}/editar-saldo")
async def api_cofrinho_editar_saldo(cofrinho_id: int, request: Request):
    """Permite editar manualmente o saldo/rendimento acumulado de um cofrinho."""
    try:
        body = await request.json()
        novo_saldo = converter_valor_monetario(body.get("saldo"), default=None)
    except Exception:
        novo_saldo = None
    if novo_saldo is None or novo_saldo < 0:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Informe um saldo válido."})
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE cofrinhos SET saldo_confirmado = ? WHERE id = ?", (round(float(novo_saldo), 2), cofrinho_id))
        conn.commit()
        return {"sucesso": True, "cofrinho_id": cofrinho_id, "saldo_confirmado": round(float(novo_saldo), 2)}
    finally:
        conn.close()


@app.get("/manifest.json")
async def get_manifest():
    """Entrega o manifesto do PWA com headers corretos para instalação no Xiaomi 12."""
    manifest_path = os.path.join(STATIC_DIR, "manifest.json")
    return FileResponse(manifest_path, media_type="application/manifest+json")


@app.get("/sw.js")
async def get_service_worker():
    """Entrega o Service Worker do PWA no escopo raiz."""
    sw_path = os.path.join(STATIC_DIR, "sw.js")
    return FileResponse(sw_path, media_type="application/javascript")


def converter_para_serializavel(obj: Any) -> Any:
    """Converte recursivamente Decimals e datas para tipos primitivos serializáveis em JSON."""
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, (date, datetime.datetime)):
        return obj.isoformat()
    if isinstance(obj, dict):
        return {str(k): converter_para_serializavel(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple, set)):
        return [converter_para_serializavel(item) for item in obj]
    return obj


@app.get("/api/dados")
async def api_dados():
    """Retorna os dados consolidados em formato JSON para atualização assíncrona."""
    dados = coletar_dados_dashboard()
    return JSONResponse(converter_para_serializavel(dados))


@app.post("/api/baixa/{transacao_id}")
@app.post("/api/contas_pagar/pagar")
@app.post("/api/contas_pagar/pagar/{transacao_id}")
@app.post("/api/obrigacoes/baixar")
@app.post("/api/obrigacoes/baixar/{transacao_id}")
@app.post("/api/lancamentos/{transacao_id}/baixar")
async def api_baixar_conta(request: Request, transacao_id: Optional[int] = None):
    """
    Executa a baixa imediata e oficial de uma conta a pagar no banco SQLite:
    - Identifica a conta financeira de débito (ex: Mercado Pago, 99Pay, Dinheiro / Carteira)
    - Deduz o valor pago diretamente do saldo dessa conta financeira
    - Registra a saída (Despesa) liquidada no extrato/lançamentos com a data do pagamento,
      categoria correspondente e referência à conta paga
    - Atualiza o status da obrigação para 'PAGA' e registra a data de liquidação
    """
    conn = conectar_db()
    try:
        payload = {}
        try:
            content_type = request.headers.get("content-type", "")
            if "application/json" in content_type:
                payload = await request.json()
            elif "form" in content_type:
                form_data = await request.form()
                payload = dict(form_data)
        except Exception:
            payload = {}

        if transacao_id is None:
            raw_id = payload.get("transacao_id") or payload.get("id") or payload.get("obrigacao_id")
            if raw_id is not None:
                transacao_id = int(raw_id)

        if not transacao_id:
            raise HTTPException(status_code=400, detail="ID da obrigação não informado.")

        resumo = saldo_service.obter_resumo_obrigacao(conn, transacao_id)
        if not resumo:
            raise HTTPException(status_code=404, detail="Obrigação não encontrada.")

        val_nominal = float(resumo.get("valor_original") or resumo.get("saldo_devedor") or 0.0)

        def _sanitizar_moeda(v_raw):
            if v_raw is None:
                return 0.0
            if isinstance(v_raw, (int, float)):
                return float(v_raw)
            s = str(v_raw).replace("R$", "").replace(" ", "").replace(".", "").replace(",", ".").strip()
            try:
                return float(s) if s else 0.0
            except Exception:
                return 0.0

        juros = _sanitizar_moeda(payload.get("juros") or payload.get("valor_encargos"))
        desconto = _sanitizar_moeda(payload.get("desconto") or payload.get("valor_desconto"))

        raw_vp = payload.get("valor_pago") or payload.get("valor")
        if raw_vp is not None and str(raw_vp).strip() != "":
            val_pago = _sanitizar_moeda(raw_vp)
        else:
            val_pago = round(val_nominal + juros - desconto, 2)

        if juros == 0.0 and desconto == 0.0 and abs(val_pago - val_nominal) > 0.001:
            dif = round(val_pago - val_nominal, 2)
            if dif > 0:
                juros = dif
            elif dif < 0:
                desconto = abs(dif)

        tipo_ajuste = "normal"
        if juros > 0:
            tipo_ajuste = "juros_multa"
        elif desconto > 0:
            tipo_ajuste = "desconto"

        hoje_str = str(payload.get("data_pagamento") or payload.get("data") or date.today().strftime("%Y-%m-%d"))[:10]

        # Identificar conta financeira de débito válida em contas_config
        cur = conn.cursor()
        cur.execute("""
            SELECT id, nome, tipo
            FROM contas_config
            WHERE COALESCE(tipo, '') != 'cofrinho'
            ORDER BY id ASC
        """)
        contas_disp = cur.fetchall()
        mapa_id = {int(c["id"]): c["nome"] for c in contas_disp}
        mapa_nome = {str(c["nome"]).strip().lower(): int(c["id"]) for c in contas_disp}

        conta_id_req = payload.get("conta_id")
        conta_nome_req = (payload.get("conta") or payload.get("conta_debito") or "").strip()

        conta_id = None
        if conta_id_req:
            try:
                cid = int(conta_id_req)
                if cid in mapa_id:
                    conta_id = cid
            except Exception:
                pass

        if not conta_id and conta_nome_req:
            conta_id = mapa_nome.get(conta_nome_req.lower())

        # Caso não tenha vindo no payload, usa a conta vinculada à obrigação
        if not conta_id:
            cid_obrig = resumo.get("conta_id")
            if cid_obrig and int(cid_obrig) in mapa_id:
                conta_id = int(cid_obrig)
            else:
                nome_obrig = str(resumo.get("conta") or "").strip().lower()
                if nome_obrig in mapa_nome:
                    conta_id = mapa_nome[nome_obrig]

        # Se a obrigação não tiver uma conta vinculada válida, usa a conta principal padrão (Mercado Pago)
        if not conta_id:
            conta_id = 1 if 1 in mapa_id else ( next(iter(mapa_id.keys())) if mapa_id else 1 )

        conta_nome = mapa_id.get(conta_id, "Mercado Pago")

        obs_baixa = f"Baixa de conta a pagar: {resumo['descricao']} ({resumo.get('categoria') or 'Geral'})"
        if juros > 0:
            obs_baixa += f" [+Juros: {formatar_moeda_br(juros)}]"
        if desconto > 0:
            obs_baixa += f" [-Desc: {formatar_moeda_br(desconto)}]"

        saldo_service.registrar_pagamento(
            conn=conn,
            transacao_id=transacao_id,
            data_pagamento=hoje_str,
            valor_pago=val_pago,
            conta_id=conta_id,
            afeta_saldo_bancario=1,
            considerado_no_marco=0,
            forma_pagamento=str(payload.get("forma_pagamento") or "Pix"),
            observacao=obs_baixa,
            tipo_ajuste_valor=tipo_ajuste,
            valor_encargos=juros,
            valor_desconto=desconto
        )
        conn.commit()

        # Recalcular saldos e métricas consolidadas após a baixa
        dados = coletar_dados_dashboard()
        contas_atualizadas = [
            {
                "id": c["id"],
                "nome": c["nome"],
                "saldo_atual": c["saldo_atual"],
                "saldo_formatado": formatar_moeda_br(c["saldo_atual"])
            }
            for c in dados["contas"]
        ]
        conta_debitada_info = next((c for c in contas_atualizadas if int(c["id"]) == int(conta_id)), None)
        novo_saldo_conta_fmt = conta_debitada_info["saldo_formatado"] if conta_debitada_info else formatar_moeda_br(0.0)

        return {
            "sucesso": True,
            "mensagem": f"Baixa de '{resumo['descricao']}' ({formatar_moeda_br(val_pago)}) debitada de {conta_nome}!",
            "transacao_id": transacao_id,
            "status": "PAGA",
            "data_liquidacao": hoje_str,
            "valor_baixado": val_pago,
            "valor_original": val_nominal,
            "juros": juros,
            "desconto": desconto,
            "conta_id": conta_id,
            "conta_nome": conta_nome,
            "novo_saldo_conta": novo_saldo_conta_fmt,
            "novo_saldo_caixa": formatar_moeda_br(dados["saldo_caixa"]),
            "contas": contas_atualizadas,
            "novos_totais": {
                "despesa_mensal": formatar_moeda_br(dados["despesa_mensal"]),
                "despesas_pagas": formatar_moeda_br(dados["despesas_pagas"]),
                "despesas_pendentes": formatar_moeda_br(dados["despesas_pendentes"]),
                "saldo_caixa": formatar_moeda_br(dados["saldo_caixa"]),
                "tot_vence_hoje": formatar_moeda_br(dados["tot_vence_hoje"]),
                "qtd_vence_hoje": len(dados["vence_hoje"]),
                "tot_atrasadas": formatar_moeda_br(dados["tot_atrasadas"]),
                "qtd_atrasadas": len(dados["atrasadas"]),
                "tot_prox7": formatar_moeda_br(dados["tot_prox7"]),
                "qtd_prox7": dados["qtd_prox7"],
                "contas": contas_atualizadas
            }
        }
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.delete("/api/transacoes/{transacao_id}")
@app.delete("/api/lancamentos/{transacao_id}")
@app.post("/api/lancamentos/{transacao_id}/excluir")
@app.post("/api/transacoes/{transacao_id}/excluir")
@app.post("/api/lancamentos/excluir")
@app.post("/contas/excluir")
@app.post("/api/contas/excluir")
async def api_excluir_conta(request: Request, transacao_id: Optional[str] = None):
    """
    Exclui ou cancela conta a pagar / despesa recorrente no banco:
    - Suporta IDs físicos (int) e IDs virtuais de projeção recorrente (ex: 'rec_123', 'virtual_123').
    - Escopo 'pontual': exclui apenas a ocorrência selecionada do mês.
    - Escopo 'recorrente': exclui a ocorrência atual e encerra/cancela as ocorrências futuras da regra.
    """
    conn = conectar_db()
    try:
        escopo = "pontual"
        content_type = request.headers.get("content-type", "")
        raw_id = transacao_id

        if not raw_id:
            if "application/json" in content_type:
                try:
                    payload = await request.json()
                    raw_id = str(payload.get("transacao_id") or payload.get("id") or "")
                    escopo = str(payload.get("escopo", "pontual")).strip().lower()
                except Exception:
                    pass
            else:
                try:
                    form = await request.form()
                    raw_id = str(form.get("transacao_id") or form.get("id") or "")
                    escopo = str(form.get("escopo", "pontual")).strip().lower()
                except Exception:
                    pass
        else:
            if "application/json" in content_type:
                try:
                    payload = await request.json()
                    if payload and "escopo" in payload:
                        escopo = str(payload.get("escopo", "pontual")).strip().lower()
                except Exception:
                    pass

        if not raw_id:
            raise HTTPException(status_code=400, detail="ID da transação não fornecido.")

        raw_str = str(raw_id).strip()
        if not raw_str.isdigit():
            # Projeção virtual (ex: 'rec_12', 'rec_12_2026-11', 'virtual_45')
            import re as _re
            m_num = _re.search(r"(\d+)", raw_str)
            m_mes = _re.search(r"(\d{4}-\d{2})", raw_str)
            data_cancel = f"{m_mes.group(1)}-01" if m_mes else date.today().strftime("%Y-%m-%d")
            cur = conn.cursor()
            try:
                desc_rec = raw_str
                cat_rec = "Recorrência"
                val_rec = 0.0
                if m_num:
                    cur.execute("SELECT descricao, categoria, valor FROM transacoes WHERE id = ?", (int(m_num.group(1)),))
                    r_rec = cur.fetchone()
                    if r_rec:
                        desc_rec = r_rec["descricao"]
                        cat_rec = r_rec["categoria"] or "Recorrência"
                        val_rec = float(r_rec["valor"] or 0.0)
                cur.execute("""
                    INSERT INTO regras_recorrentes_canceladas (descricao, categoria, valor, data_cancelamento, motivo, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (desc_rec, cat_rec, val_rec, data_cancel, f"Exclusão pontual ({raw_str})", datetime.datetime.now().isoformat()))
                conn.commit()
                return {"sucesso": True, "id": raw_str, "mensagem": f"Ocorrência '{desc_rec}' removida para o mês selecionado."}
            except Exception as e_rec:
                conn.rollback()
                raise HTTPException(status_code=500, detail=f"Erro ao cancelar ocorrência recorrente: {e_rec}")

        transacao_id_int = int(raw_str)
        cur = conn.cursor()
        cur.execute("SELECT * FROM transacoes WHERE id = ?", (transacao_id_int,))
        row = cur.fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Lançamento não encontrado no banco de dados.")
        transacao_id = transacao_id_int

        desc = row["descricao"]
        dt = row["data"]
        cat = row["categoria"]
        val = float(row["valor"] or 0.0)

        # Garantir tabelas de registro de cancelamento e histórico de exclusão
        cur.execute("""
            CREATE TABLE IF NOT EXISTS regras_recorrentes_canceladas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                descricao TEXT NOT NULL,
                categoria TEXT,
                valor REAL,
                data_cancelamento TEXT NOT NULL,
                motivo TEXT,
                created_at TEXT
            )
        """)
        cur.execute("""
            CREATE TABLE IF NOT EXISTS transacoes_excluidas_historico (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                transacao_id INTEGER,
                descricao TEXT NOT NULL,
                data_transacao TEXT,
                ano INTEGER,
                mes INTEGER,
                valor REAL,
                categoria TEXT,
                conta TEXT,
                data_exclusao TEXT NOT NULL
            )
        """)

        ano_t = int(str(dt)[:4]) if dt and len(str(dt)) >= 4 else 0
        mes_t = int(str(dt)[5:7]) if dt and len(str(dt)) >= 7 else 0
        conta_t = row["conta"] if "conta" in row.keys() else ""

        def limpar_filhos_e_historico(tid: int, t_desc: str, t_dt: str, t_val: float, t_cat: str, t_conta: str):
            # Deletar filhos com Foreign Key ANTES da transação pai
            cur.execute("DELETE FROM pagamentos_despesas WHERE transacao_id = ?", (tid,))
            cur.execute("DELETE FROM planejamento_metas WHERE transacao_alvo_id = ?", (tid,))
            cur.execute("DELETE FROM planejamento_prioridades_atrasados WHERE transacao_id = ?", (tid,))
            cur.execute("DELETE FROM veiculo_abastecimentos WHERE transacao_id = ?", (tid,))
            cur.execute("DELETE FROM planejamento_despesas_eventuais WHERE transacao_id = ?", (tid,))
            cur.execute("UPDATE transacoes SET renegociacao_origem_id = NULL WHERE renegociacao_origem_id = ?", (tid,))
            
            # Registrar em transacoes_excluidas_historico
            a = int(str(t_dt)[:4]) if t_dt and len(str(t_dt)) >= 4 else 0
            m = int(str(t_dt)[5:7]) if t_dt and len(str(t_dt)) >= 7 else 0
            cur.execute("""
                INSERT INTO transacoes_excluidas_historico 
                (transacao_id, descricao, data_transacao, ano, mes, valor, categoria, conta, data_exclusao)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))
            """, (tid, t_desc, t_dt, a, m, t_val, t_cat, t_conta))

            # Deletar transação pai
            cur.execute("DELETE FROM transacoes WHERE id = ?", (tid,))

        if escopo in ("recorrente", "este_e_proximos", "todos_proximos"):
            # 1. Registrar cancelamento da regra
            cur.execute("""
                INSERT INTO regras_recorrentes_canceladas (descricao, categoria, valor, data_cancelamento, motivo, created_at)
                VALUES (?, ?, ?, ?, 'Cancelado pelo usuário em Contas a Pagar Imediatas', datetime('now'))
            """, (desc, cat, val, str(dt)[:10]))

            # 2. Excluir esta ocorrência e quaisquer ocorrências futuras pendentes com mesma descrição
            cur.execute("""
                SELECT id, descricao, data, valor, categoria, conta FROM transacoes
                WHERE id = ? 
                   OR (tipo = 'despesa' AND (pago = 0 OR pago IS NULL) 
                       AND LOWER(TRIM(descricao)) = LOWER(TRIM(?)) 
                       AND data >= ?)
            """, (transacao_id, desc, dt))
            linhas_excluir = cur.fetchall()

            for r_exc in linhas_excluir:
                limpar_filhos_e_historico(
                    r_exc["id"], r_exc["descricao"], r_exc["data"],
                    float(r_exc["valor"] or 0.0), r_exc["categoria"] or "", r_exc["conta"] or ""
                )

            conn.commit()
            qtd_removidas = len(linhas_excluir)
            msg = f"Regra de '{desc}' encerrada com sucesso! {qtd_removidas} ocorrência(s) removida(s) (este mês e futuras)."
        else:
            # Exclusão apenas deste lançamento pontual
            limpar_filhos_e_historico(transacao_id, desc, dt, val, cat, conta_t)
            conn.commit()
            msg = f"Lançamento '{desc}' ({formatar_moeda_br(val)}) excluído com sucesso do mês selecionado."

        # Recalcular métricas do dashboard após a exclusão
        dados = coletar_dados_dashboard()
        return {
            "sucesso": True,
            "id": transacao_id,
            "transacao_id": transacao_id,
            "mensagem": msg,
            "escopo": escopo,
            "novos_totais": {
                "despesa_mensal": formatar_moeda_br(dados["despesa_mensal"]),
                "despesas_pagas": formatar_moeda_br(dados["despesas_pagas"]),
                "despesas_pendentes": formatar_moeda_br(dados["despesas_pendentes"]),
                "saldo_caixa": formatar_moeda_br(dados["saldo_caixa"]),
                "tot_vence_hoje": formatar_moeda_br(dados["tot_vence_hoje"]),
                "qtd_vence_hoje": len(dados["vence_hoje"]),
                "tot_atrasadas": formatar_moeda_br(dados["tot_atrasadas"]),
                "qtd_atrasadas": len(dados["atrasadas"]),
                "tot_prox7": formatar_moeda_br(dados["tot_prox7"]),
                "qtd_prox7": dados["qtd_prox7"]
            }
        }
    except HTTPException:
        raise
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/meta-horas")
async def api_salvar_meta_horas(request: Request, horas: Optional[str] = Form(None)):
    """
    Atualiza as horas de meta de hoje e retorna todos os indicadores dependentes recalculados
    (meta em reais a R$ 35/h, faturamento, restante, cobertura e horas restantes).
    Suporta Content-Type application/json e multipart/form-data.
    """
    raw_horas = horas
    if raw_horas is None:
        try:
            content_type = request.headers.get("content-type", "")
            if "application/json" in content_type:
                payload = await request.json()
                raw_horas = payload.get("horas")
            else:
                form = await request.form()
                raw_horas = form.get("horas")
        except Exception:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Formato de requisição inválido."})

    if raw_horas is None or str(raw_horas).strip() == "":
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Informe a quantidade de horas (entre 0,5h e 16h)."})

    try:
        valor_horas = float(str(raw_horas).strip().replace(",", "."))
    except Exception:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Valor de horas inválido."})

    if valor_horas < 0.5 or valor_horas > 16.0:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Horas inválidas (permitido entre 0,5h e 16h)."})

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("UPDATE config_dashboard SET valor = ? WHERE chave = ?", (str(valor_horas), "horas_hoje_planejadas"))
        if cur.rowcount == 0:
            cur.execute("INSERT INTO config_dashboard (chave, valor) VALUES (?, ?)", ("horas_hoje_planejadas", str(valor_horas)))
        conn.commit()

        foco = obter_foco_hoje(conn)
        return {
            "sucesso": True,
            "horas": valor_horas,
            "nova_meta": formatar_moeda_br(foco["meta_bruta_hoje"]),
            "meta_bruta_hoje": foco["meta_bruta_hoje"],
            "meta_bruta_formatada": formatar_moeda_br(foco["meta_bruta_hoje"]),
            "bruto_hoje": foco["bruto_hoje"],
            "bruto_formatado": formatar_moeda_br(foco["bruto_hoje"]),
            "restante_meta_hoje": foco["restante_meta_hoje"],
            "restante_formatado": formatar_moeda_br(foco["restante_meta_hoje"]),
            "pct_meta_hoje": foco["pct_meta_hoje"],
            "horas_restantes": foco["horas_restantes"],
            "qtd_turnos": foco["qtd_turnos_hoje"],
            "horas_real": foco["horas_hoje_real"]
        }
    finally:
        conn.close()


# =============================================================================
# CHAT INTELIGENTE COM GEMINI API NATIVO NO OIKOS (/api/chat)
# =============================================================================

def obter_contexto_oikos_para_gemini(conn: sqlite3.Connection) -> Dict[str, Any]:
    hoje = date.today().isoformat()
    dias_semana = ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]
    dia_str = dias_semana[date.today().weekday()]

    cur = conn.cursor()
    # Saldos consolidados das contas de movimentação
    res_saldo = saldo_service.calcular_saldo_consolidado(conn)
    saldo_livre = float(res_saldo.get("saldo_consolidado", 0.0))
    contas_lista = res_saldo.get("contas", [])
    saldos_txt = [
        f"- {c['conta_nome']}: R$ {float(c['saldo_atual']):.2f}"
        for c in contas_lista
        if c.get("tipo") != "cofrinho"
    ]

    # Últimas 5 transações no sistema
    cur.execute("SELECT id, data, descricao, valor, tipo, conta, categoria FROM transacoes ORDER BY id DESC LIMIT 5")
    trans_recentes = cur.fetchall()
    trans_txt = [
        f"- {t[4].upper() if len(t) > 4 and t[4] else 'LANCAMENTO'}: {t[2]} R$ {float(t[3]):.2f} ({t[5]} | {t[6]})"
        for t in trans_recentes
    ]

    # Turno hoje do Oikos Drive
    cur.execute("SELECT id, ganho_online, ganho_dinheiro_pix, ganho_bruto, horas, km FROM turnos WHERE data = ? ORDER BY id DESC LIMIT 1", (hoje,))
    th = cur.fetchone()
    if th:
        turno_txt = f"Turno de hoje: R$ {float(th[1] or 0):.2f} online + R$ {float(th[2] or 0):.2f} dinheiro (Total R$ {float(th[3] or 0):.2f}, {float(th[4] or 0)}h, {float(th[5] or 0)}km)"
    else:
        turno_txt = "Nenhum turno registrado hoje ainda."

    return {
        "hoje": hoje,
        "dia_semana": dia_str,
        "saldo_livre": saldo_livre,
        "saldos": "\n".join(saldos_txt) if saldos_txt else "Sem contas de movimentação cadastradas.",
        "ultimas_trans": "\n".join(trans_txt) if trans_txt else "Nenhum lançamento recente.",
        "turno_hoje": turno_txt
    }


def executar_acao_ia(conn: sqlite3.Connection, action: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Executa a ação identificada pelo Gemini diretamente na base SQLite financas_casa.db.
    """
    cur = conn.cursor()
    acao = str(action.get("acao", "")).lower().strip()
    hoje = date.today().isoformat()

    if acao == "transacao":
        tipo = str(action.get("tipo", "despesa")).lower().strip()
        if tipo not in ["despesa", "receita"]:
            tipo = "despesa"
        try:
            valor = float(action.get("valor", 0.0))
        except (ValueError, TypeError):
            valor = 0.0

        if valor <= 0:
            return False, "Valor inválido para a transação."

        descricao = str(action.get("descricao", "Lançamento via Chat")).strip() or "Lançamento via Chat"
        categoria_raw = str(action.get("categoria", "")).strip()
        conta_raw = str(action.get("conta", "Mercado Pago")).strip()

        # Identificação da conta bancária no banco
        cur.execute("SELECT id, nome FROM contas_config WHERE nome LIKE ?", (f"%{conta_raw}%",))
        rc = cur.fetchone()
        if rc:
            conta_id = rc[0]
            conta_oficial = rc[1]
        else:
            if any(k in conta_raw.lower() for k in ["mp", "mercado", "pago"]):
                conta_id = 1
                conta_oficial = "Mercado Pago"
            elif any(k in conta_raw.lower() for k in ["dinheiro", "carteira", "especie", "bolso"]):
                conta_id = 2
                conta_oficial = "Dinheiro / Carteira"
            elif any(k in conta_raw.lower() for k in ["99", "99pay", "app"]):
                conta_id = 1779
                conta_oficial = "99Pay"
            else:
                conta_id = 1
                conta_oficial = "Mercado Pago"

        # Identificação da categoria contábil
        c_low = categoria_raw.lower()
        d_low = descricao.lower()
        if any(k in c_low or k in d_low for k in ["gasolina", "combustivel", "combustível", "etanol", "posto", "abasteci"]):
            categoria_oficial = "Combustível (Trabalho)"
        elif any(k in c_low or k in d_low for k in ["mercado", "supermercado", "feira", "compras", "açougue", "acougue"]):
            categoria_oficial = "Supermercado / Feira"
        elif any(k in c_low or k in d_low for k in ["lanche", "restaurante", "almoco", "almoço", "jantar", "ifood", "comida", "pizza"]):
            categoria_oficial = "Restaurante"
        elif any(k in c_low or k in d_low for k in ["farmacia", "farmácia", "drogaria", "remedio", "remédio", "medicamento"]):
            categoria_oficial = "Medicamentos"
        elif any(k in c_low or k in d_low for k in ["corrida", "99", "uber", "passageiro"]) and tipo == "receita":
            categoria_oficial = "99 / Chaves (Carlos)"
        elif any(k in c_low or k in d_low for k in ["salario", "salário"]):
            categoria_oficial = "Salário Fernanda" if "fernanda" in d_low else "Outros"
        elif categoria_raw:
            categoria_oficial = categoria_raw
        else:
            categoria_oficial = "Outros"

        data_trans = str(action.get("data", hoje)).strip() or hoje
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, conta, conta_id, pago, status_pagamento, afeta_saldo_bancario)
            VALUES (?, ?, ?, ?, ?, ?, ?, 1, 'pago', 1)
        """, (data_trans, descricao, valor, tipo, categoria_oficial, conta_oficial, conta_id))
        conn.commit()
        return True, f"{tipo.capitalize()} '{descricao}' de {formatar_moeda_br(valor)} registrada em {conta_oficial} ({categoria_oficial})."

    elif acao == "turno":
        data_turno = str(action.get("data", hoje)).strip() or hoje
        try:
            g_onl = float(action.get("online", 0.0) or 0.0)
        except Exception:
            g_onl = 0.0
        try:
            g_din = float(action.get("dinheiro", 0.0) or 0.0)
        except Exception:
            g_din = 0.0

        g_bruto = round(g_onl + g_din, 2)
        try:
            h_val = float(action.get("horas", 0.0) or 0.0)
        except Exception:
            h_val = 0.0
        try:
            km_val = float(action.get("km", 0.0) or 0.0)
        except Exception:
            km_val = 0.0

        c_val = round(km_val * 0.38, 2) if km_val > 0 else 0.0
        obs = str(action.get("obs", "")).strip()

        cur.execute("SELECT id FROM turnos WHERE data = ? ORDER BY id DESC LIMIT 1", (data_turno,))
        row_t = cur.fetchone()
        if row_t:
            tid = row_t[0]
            cur.execute("""
                UPDATE turnos
                SET ganho_online = ?, ganho_dinheiro_pix = ?, ganho_bruto = ?,
                    horas = CASE WHEN ? > 0 THEN ? ELSE horas END,
                    km = CASE WHEN ? > 0 THEN ? ELSE km END,
                    combustivel = CASE WHEN ? > 0 THEN ? ELSE combustivel END,
                    observacao = CASE WHEN ? != '' THEN ? ELSE observacao END,
                    status_turno = 'encerrado'
                WHERE id = ?
            """, (g_onl, g_din, g_bruto, h_val, h_val, km_val, km_val, c_val, c_val, obs, obs, tid))
            conn.commit()
            return True, f"Turno #{tid} atualizado: {formatar_moeda_br(g_onl)} online + {formatar_moeda_br(g_din)} dinheiro (Total: {formatar_moeda_br(g_bruto)})."
        else:
            cur.execute("""
                INSERT INTO turnos (
                    data, periodo, horas, km, ganho_bruto, ganho_online, ganho_dinheiro_pix,
                    combustivel, observacao, plataforma, status_turno, status_conciliacao, created_at
                ) VALUES (?, 'Manhã', ?, ?, ?, ?, ?, ?, ?, '99', 'encerrado', 'conciliado', ?)
            """, (data_turno, h_val, km_val, g_bruto, g_onl, g_din, c_val, obs, datetime.datetime.now().isoformat()))
            conn.commit()
            return True, f"Turno de {formatar_moeda_br(g_bruto)} ({formatar_moeda_br(g_onl)} online + {formatar_moeda_br(g_din)} dinheiro) registrado com sucesso!"

    return False, "Tipo de ação não reconhecido."


def processar_fallback_nlp(mensagem: str, conn: sqlite3.Connection) -> Tuple[Optional[Dict[str, Any]], str]:
    """
    Parser NLP local resiliente para o Assistente Oikos:
    - Reconhece registro de turnos da 99
    - Informa saldos e consolidados
    - Reconhece e lança gastos/receitas em linguagem natural via interpretação semântica
    """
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



# =============================================================================
# IA - INTERPRETAÇÃO DE TRANSAÇÕES EM LINGUAGEM NATURAL (/api/ia/interpretar-transacao)
# =============================================================================

def interpretar_frase_transacao_com_fallback(texto: str, conn: sqlite3.Connection) -> Dict[str, Any]:
    """
    Interpreta texto em linguagem natural combinando Gemini API estruturado
    com fallback semântico local resiliente.
    """
    hoje_date = date.today()
    hoje_iso = hoje_date.isoformat()
    ontem_iso = (hoje_date - timedelta(days=1)).isoformat()
    anteontem_iso = (hoje_date - timedelta(days=2)).isoformat()

    # 1. Carrega categorias e contas reais do banco
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT categoria FROM transacoes WHERE categoria IS NOT NULL AND TRIM(categoria) != ''")
    cats_db = [r[0] for r in cur.fetchall()]
    if not cats_db:
        cats_db = ["Alimentação", "Moradia/Contas", "HABITAÇÃO", "Transporte", "Combustível", "Saúde", "Pessoal", "Salário", "99 / Chaves (Carlos)"]

    cur.execute("SELECT nome FROM contas_config WHERE tipo != 'cofrinho'")
    contas_db = [r[0] for r in cur.fetchall()]
    if not contas_db:
        contas_db = ["Mercado Pago", "Dinheiro / Carteira", "99Pay"]

    # 2. Tenta Gemini API se houver GEMINI_API_KEY no ambiente
    api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
    if api_key:
        try:
            from google import genai
            from google.genai import types

            client_gemini = genai.Client(api_key=api_key)
            prompt_sistema = f"""Você é um assistente financeiro especialista em extrair dados de transações a partir de texto em linguagem natural.
Data de referência de HOJE: {hoje_iso}.
Data de ONTEM: {ontem_iso}.
Data de ANTEONTEM: {anteontem_iso}.

Categorias válidas disponíveis no banco: {cats_db}.
Contas disponíveis no banco: {contas_db}.

Extraia estritamente um JSON estruturado com o formato:
{{
  "tipo": "despesa" ou "receita",
  "descricao": string com o motivo/local curto e conciso (ex: "Luz", "Almoço", "Corrida 99"),
  "valor": float positivo,
  "data": "YYYY-MM-DD",
  "categoria_sugerida": string (selecione a mais próxima da lista de categorias válidas),
  "conta_sugerida": string (selecione a mais próxima da lista de contas disponíveis)
}}
"""
            resp = client_gemini.models.generate_content(
                model="gemini-2.5-flash",
                contents=texto,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1,
                    system_instruction=prompt_sistema
                )
            )
            if resp and resp.text:
                dados_gemini = json.loads(resp.text)
                if isinstance(dados_gemini, dict) and "valor" in dados_gemini:
                    return {
                        "sucesso": True,
                        "motor": "gemini-api",
                        "dados": {
                            "tipo": str(dados_gemini.get("tipo", "despesa")).lower().strip(),
                            "descricao": str(dados_gemini.get("descricao", "Transação")).strip(),
                            "valor": float(dados_gemini.get("valor", 0.0)),
                            "data": str(dados_gemini.get("data", hoje_iso))[:10],
                            "categoria_sugerida": str(dados_gemini.get("categoria_sugerida", "Outros")).strip(),
                            "conta_sugerida": str(dados_gemini.get("conta_sugerida", "Mercado Pago")).strip()
                        }
                    }
        except Exception as e:
            logger.warning(f"[IA Transação] Falha ao processar com Gemini API: {e}. Acionando fallback semântico.")

    # 3. Fallback Semântico Local Determinístico (Alta Resiliência e Offline-first)
    t_lower = texto.lower().strip()

    # Identificar Tipo (receita vs despesa)
    palavras_receita = ["recebi", "ganhei", "entrou", "salario", "salário", "pix recebido", "deposito", "depósito", "corrida", "venda", "recebimento"]
    eh_receita = any(w in t_lower for w in palavras_receita) and not any(w in t_lower for w in ["paguei", "gastei", "comprei"])
    tipo = "receita" if eh_receita else "despesa"

    # Identificar Valor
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
        m_dia = re.search(r'(?:dia\s*)?(\d{1,2})(?:/(\d{1,2}))?', t_lower)
        if m_dia and m_dia.group(1) and not (m_val and m_dia.group(1) == m_val.group(1)):
            dia = int(m_dia.group(1))
            mes = int(m_dia.group(2)) if m_dia.group(2) else hoje_date.month
            ano = hoje_date.year
            try:
                data_res = date(ano, mes, dia).isoformat()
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


@app.post("/api/ia/interpretar-transacao")
async def api_ia_interpretar_transacao(request: Request):
    """
    Endpoint de IA para interpretar uma frase em linguagem natural e extrair dados
    estruturados de transação para pré-preenchimento no frontend.
    """
    try:
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            body = await request.json()
            texto = str(body.get("texto", "")).strip()
        else:
            form = await request.form()
            texto = str(form.get("texto", "")).strip()

        if not texto:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Texto não fornecido para interpretação."})

        conn = conectar_db()
        try:
            resultado = interpretar_frase_transacao_com_fallback(texto, conn)
            return JSONResponse(resultado)
        finally:
            conn.close()
    except Exception as e:
        logger.error(f"[API IA Interpretar] Erro inesperado: {e}")
        return JSONResponse(status_code=500, content={"sucesso": False, "erro": f"Erro interno ao interpretar transação: {str(e)}"})


@app.post("/api/chat")
async def api_chat(request: Request):
    """
    Endpoint de Chat Inteligente integrado com Gemini API nativo e financas_casa.db.
    Recebe { "mensagem": str }.
    Trata erros sem retornar 500, oferecendo feedback claro e processamento resiliente.
    """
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

        system_instruction = f"""Você é o Konos, o mordomo financeiro da Oikonomia (o ecossistema financeiro familiar e operacional de Carlos e família).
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
   ACTION: {{"acao": "transacao", "tipo": "despesa"|"receita", "valor": float, "descricao": "<descrição curta>", "categoria": "<categoria>", "conta": "Mercado Pago"|"Dinheiro / Carteira"|"99Pay"}}
   Seguido imediatamente na próxima linha por uma confirmação curta e direta do registro.

2. Se a mensagem for sobre REGISTRAR ou ATUALIZAR TURNO do Oikos Drive (ex: "turno de hoje 150 online e 40 dinheiro"):
   Você DEVE incluir OBRIGATORIAMENTE na PRIMEIRA LINHA da resposta um comando no formato:
   ACTION: {{"acao": "turno", "data": "{ctx['hoje']}", "online": float, "dinheiro": float, "horas": float, "km": float, "obs": ""}}
   Seguido imediatamente na próxima linha por uma confirmação curta e direta.

3. Se a mensagem for uma DÚVIDA ou PERGUNTA (ex: "quanto tenho no Mercado Pago?", "qual meu saldo?"):
   Responda de forma direta e curta em 1 linha com os números exatos dos saldos acima, sem linha ACTION.
"""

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
# ROTAS DO MÓDULO DE PATRIMÔNIO & BENS
# ============================================================================
import patrimonio_service



# =============================================================================
# ROTAS DA API: PLANEJAMENTO DE RENDA VARIÁVEL E DESPESAS ANUAIS / EVENTUAIS
# =============================================================================

@app.post("/api/planejamento/meses-amostra")
async def api_salvar_meses_amostra(request: Request):
    dados = await request.json()
    meses_ativos = dados.get("meses_ativos", [])
    meses_confirmados = dados.get("meses_confirmados", [])
    qualidade_map = dados.get("qualidade_map", {})
    conn = conectar_db()
    try:
        import planejamento_anual_service
        ok = planejamento_anual_service.salvar_selecao_meses_amostra(
            conn, meses_ativos, meses_confirmados, qualidade_map
        )
        return JSONResponse({"sucesso": ok})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/grupo/baixar")
async def api_grupo_baixar(request: Request):
    """
    Executa a baixa em lote de todas as obrigações pendentes de um grupo (Cartão ou Paga Leve):
    - Baixa cada transação individualmente respeitando a conta de liquidação
    - Atualiza os saldos bancários e registros oficiais
    - Retorna resumo detalhado para atualização instantânea da UI
    """
    conn = conectar_db()
    try:
        payload = await request.json()
        transacao_ids = payload.get("transacao_ids", [])
        if not transacao_ids:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Nenhum ID de transação informado."})

        cur = conn.cursor()
        hoje_str = date.today().strftime("%Y-%m-%d")
        baixadas = 0
        total_baixado = 0.0

        def _sanitizar_grp(v_raw):
            if v_raw is None: return 0.0
            if isinstance(v_raw, (int, float)): return float(v_raw)
            s = str(v_raw).replace("R$", "").replace(" ", "").replace(".", "").replace(",", ".").strip()
            try: return float(s) if s else 0.0
            except Exception: return 0.0

        juros_grp = _sanitizar_grp(payload.get("juros") or payload.get("valor_encargos"))
        desconto_grp = _sanitizar_grp(payload.get("desconto") or payload.get("valor_desconto"))
        conta_req = payload.get("conta_id") or payload.get("conta")
        data_pagamento = str(payload.get("data_pagamento") or hoje_str)[:10]

        cur.execute("SELECT id, nome FROM contas_config WHERE nome = 'Mercado Pago'")
        r_mp = cur.fetchone()
        cid_padrao = r_mp["id"] if r_mp else 1

        cur.execute("SELECT id, nome FROM cartoes")
        cartoes_cadastrados = {r["id"]: r["nome"] for r in cur.fetchall()}
        cartao_detectado_id = None
        cartao_detectado_nome = None

        for idx, tid in enumerate(transacao_ids):
            cur.execute("SELECT id, pago, valor, conta, conta_id, descricao FROM transacoes WHERE id = ?", (tid,))
            r = cur.fetchone()
            if r and r["pago"] == 0:
                val = float(r["valor"] or 0.0)
                cid = conta_req if conta_req else (r["conta_id"] if r["conta_id"] else cid_padrao)
                j_item = juros_grp if idx == 0 else 0.0
                d_item = desconto_grp if idx == 0 else 0.0
                val_item_pago = round(val + j_item - d_item, 2)
                try:
                    saldo_service.registrar_pagamento(
                        conn=conn,
                        transacao_id=tid,
                        data_pagamento=data_pagamento,
                        valor_pago=val_item_pago,
                        conta_id=cid,
                        afeta_saldo_bancario=1,
                        considerado_no_marco=0,
                        forma_pagamento="Pix",
                        tipo_ajuste_valor="juros_multa" if j_item > 0 else ("desconto" if d_item > 0 else "normal"),
                        valor_encargos=j_item,
                        valor_desconto=d_item
                    )
                except Exception:
                    cur.execute("""
                        UPDATE transacoes
                        SET pago = 1, status_pagamento = 'pago', data_liquidacao = ?, valor_pago = ?, juros = ?, desconto = ?
                        WHERE id = ?
                    """, (data_pagamento, val_item_pago, j_item, d_item, tid))
                baixadas += 1
                total_baixado += val_item_pago
                if r and (r["conta_id"] in cartoes_cadastrados or r["conta"] in cartoes_cadastrados.values()):
                    cartao_detectado_id = r["conta_id"] if r["conta_id"] in cartoes_cadastrados else [k for k, v in cartoes_cadastrados.items() if v == r["conta"]][0]
                    cartao_detectado_nome = cartoes_cadastrados.get(cartao_detectado_id, r["conta"])

        # Se as despesas liquidadas forem de cartão de crédito, gera o débito consolidado de Pagamento de Fatura na conta pagadora
        if cartao_detectado_nome and total_baixado > 0:
            cid_final = conta_req if conta_req else cid_padrao
            cur.execute("SELECT nome FROM contas_config WHERE id = ?", (cid_final,))
            r_c_nome = cur.fetchone()
            nome_conta_debito = r_c_nome[0] if r_c_nome else 'Mercado Pago'
            mes_ref_fatura = data_pagamento[:7]
            cur.execute("""
                INSERT INTO transacoes
                (data, descricao, valor, tipo, categoria, conta, conta_id, pago, afeta_saldo_bancario, status_pagamento, data_liquidacao, ref_externa, juros, desconto)
                VALUES (?, ?, ?, 'despesa', 'Pagamento de fatura', ?, ?, 1, 1, 'PAGA', ?, ?, ?, ?)
            """, (
                data_pagamento,
                f"Pagamento de fatura {cartao_detectado_nome}",
                round(total_baixado, 2),
                nome_conta_debito,
                cid_final,
                data_pagamento,
                f"fatura_cartao:{cartao_detectado_id}:{mes_ref_fatura}",
                juros_grp,
                desconto_grp
            ))

        conn.commit()
        return {
            "sucesso": True,
            "mensagem": f"{baixadas} obrigações baixadas com sucesso! Total: {formatar_moeda_br(total_baixado)}",
            "baixadas": baixadas,
            "total_baixado": total_baixado,
            "transacao_ids": transacao_ids
        }
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/grupo/desfazer")
async def api_grupo_desfazer(request: Request):
    """
    Reverte em lote os pagamentos de todas as obrigações quitadas de um grupo:
    - Retorna cada obrigação para pendente
    - Recompõe integralmente os saldos bancários auditados
    """
    conn = conectar_db()
    try:
        payload = await request.json()
        transacao_ids = payload.get("transacao_ids", [])
        motivo = payload.get("motivo", "Desfazer pagamento em lote do grupo")
        if not transacao_ids:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Nenhum ID de transação informado."})

        cur = conn.cursor()
        desfeitas = 0
        total_desfeito = 0.0

        for tid in transacao_ids:
            cur.execute("SELECT id, pago, valor FROM transacoes WHERE id = ?", (tid,))
            r = cur.fetchone()
            if r and r["pago"] == 1:
                saldo_service.desfazer_pagamento_transacao(conn, tid, motivo=motivo)
                desfeitas += 1
                total_desfeito += float(r["valor"] or 0.0)

        return {
            "sucesso": True,
            "mensagem": f"{desfeitas} pagamentos desfeitos com sucesso! Total recomposto: {formatar_moeda_br(total_desfeito)}",
            "desfeitas": desfeitas,
            "total_desfeito": total_desfeito,
            "transacao_ids": transacao_ids
        }
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/planejamento/cenarios")
async def api_salvar_cenarios_renda(request: Request):
    dados = await request.json()
    ano = int(dados.get("ano", datetime.date.today().year))
    mes = int(dados.get("mes", datetime.date.today().month))

    estavel_raw = dados.get("estavel_manual")
    cons_raw = dados.get("conservador_manual")
    hab_raw = dados.get("habitual_manual")
    fav_raw = dados.get("favoravel_manual")

    estavel_val = float(estavel_raw) if (estavel_raw is not None and str(estavel_raw).strip() != "") else None
    cons_val = float(cons_raw) if (cons_raw is not None and str(cons_raw).strip() != "") else None
    hab_val = float(hab_raw) if (hab_raw is not None and str(hab_raw).strip() != "") else None
    fav_val = float(fav_raw) if (fav_raw is not None and str(fav_raw).strip() != "") else None

    obs = dados.get("observacoes")

    conn = conectar_db()
    try:
        import planejamento_anual_service
        ok = planejamento_anual_service.salvar_cenarios_renda(
            conn, ano, mes, estavel_val, cons_val, hab_val, fav_val, obs
        )
        return JSONResponse({"sucesso": ok})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/planejamento/natureza-despesa")
async def api_salvar_natureza_despesa(request: Request):
    dados = await request.json()
    categoria = dados.get("categoria")
    natureza = dados.get("natureza")
    if not categoria or not natureza:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Categoria e natureza são obrigatórios."})

    conn = conectar_db()
    try:
        import planejamento_anual_service
        ok = planejamento_anual_service.salvar_classificacao_natureza(conn, categoria, natureza)
        return JSONResponse({"sucesso": ok})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/planejamento/despesas-eventuais")
async def api_criar_despesa_eventual(request: Request):
    dados = await request.json()
    conn = conectar_db()
    try:
        import planejamento_anual_service
        new_id = planejamento_anual_service.criar_despesa_eventual(conn, dados)
        return JSONResponse({"sucesso": True, "id": new_id})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/planejamento/despesas-eventuais/{despesa_id}/editar")
async def api_editar_despesa_eventual(despesa_id: int, request: Request):
    dados = await request.json()
    conn = conectar_db()
    try:
        import planejamento_anual_service
        ok = planejamento_anual_service.atualizar_despesa_eventual(conn, despesa_id, dados)
        if not ok:
            return JSONResponse(status_code=404, content={"sucesso": False, "erro": "Compromisso não encontrado."})
        return JSONResponse({"sucesso": True})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/planejamento/despesas-eventuais/{despesa_id}/conciliar")
async def api_conciliar_despesa_eventual(despesa_id: int, request: Request):
    dados = await request.json()
    valor_pago = float(dados.get("valor_pago", 0.0))
    data_pag = dados.get("data_pagamento") or datetime.date.today().strftime("%Y-%m-%d")
    baixar_reserva = bool(dados.get("baixar_reserva_cofrinho", True))

    conn = conectar_db()
    try:
        import planejamento_anual_service
        ok = planejamento_anual_service.conciliar_pagamento_despesa_eventual(
            conn, despesa_id, valor_pago, data_pag, baixar_reserva
        )
        return JSONResponse({"sucesso": ok})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/planejamento/despesas-eventuais/{despesa_id}/excluir")
async def api_excluir_despesa_eventual(despesa_id: int):
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM planejamento_despesas_eventuais WHERE id = ?", (despesa_id,))
        conn.commit()
        return JSONResponse({"sucesso": True})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


# =============================================================================
# MÓDULO: SIMULADOR DE DECISÃO (URGÊNCIA, NECESSIDADE, DESEJO)
# =============================================================================

@app.get("/simulador", response_class=HTMLResponse)
async def pagina_simulador(request: Request):
    conn = conectar_db()
    try:
        cur = conn.cursor()
        # 1. Obter Teto do Orçamento
        cur.execute("SELECT valor FROM simulador_config WHERE chave = 'teto_orcamento'")
        row_cfg = cur.fetchone()
        teto_orcamento = float(row_cfg["valor"]) if row_cfg else 1500.00

        # 2. Obter Demandas do Simulador
        cur.execute("""
            SELECT id, descricao, valor_estimado, tipo, solicitante, selecionado, status, criado_em
            FROM simulador_itens
            ORDER BY CASE WHEN status = 'rascunho' THEN 0 ELSE 1 END,
                     CASE tipo WHEN 'urgencia' THEN 1 WHEN 'necessidade' THEN 2 ELSE 3 END,
                     id DESC
        """)
        itens_rows = cur.fetchall()
        itens = [dict(r) for r in itens_rows]

        # 3. Totais e Métricas em Tempo Real
        total_marcado = 0.0
        comp_urgencia = 0.0
        comp_necessidade = 0.0
        comp_desejo = 0.0

        for it in itens:
            val = float(it.get("valor_estimado") or 0.0)
            it["valor_formatado"] = formatar_moeda_br(val)
            if it.get("selecionado") == 1:
                total_marcado += val
                tipo = str(it.get("tipo") or "").lower()
                if tipo == "urgencia":
                    comp_urgencia += val
                elif tipo == "necessidade":
                    comp_necessidade += val
                elif tipo == "desejo":
                    comp_desejo += val

        total_marcado = round(total_marcado, 2)
        saldo_restante = round(teto_orcamento - total_marcado, 2)

        pct_urgencia = round((comp_urgencia / total_marcado * 100), 1) if total_marcado > 0 else 0.0
        pct_necessidade = round((comp_necessidade / total_marcado * 100), 1) if total_marcado > 0 else 0.0
        pct_desejo = round((comp_desejo / total_marcado * 100), 1) if total_marcado > 0 else 0.0

        # 4. Obter Contas e Cartões para modal de aprovação
        cur.execute("SELECT id, nome FROM contas_config WHERE COALESCE(tipo, '') != 'cofrinho' ORDER BY nome")
        contas = [dict(r) for r in cur.fetchall()]

        cur.execute("SELECT id, nome FROM cartoes ORDER BY nome")
        cartoes = [dict(r) for r in cur.fetchall()]

        return templates.TemplateResponse(
            request=request,
            name="simulador.html",
            context={
                "active_tab": "simulador",
                "itens": itens,
                "teto_orcamento": teto_orcamento,
                "teto_formatado": formatar_moeda_br(teto_orcamento),
                "total_marcado": total_marcado,
                "total_marcado_formatado": formatar_moeda_br(total_marcado),
                "saldo_restante": saldo_restante,
                "saldo_restante_formatado": formatar_moeda_br(saldo_restante),
                "comp_urgencia": comp_urgencia,
                "comp_necessidade": comp_necessidade,
                "comp_desejo": comp_desejo,
                "comp_urgencia_formatado": formatar_moeda_br(comp_urgencia),
                "comp_necessidade_formatado": formatar_moeda_br(comp_necessidade),
                "comp_desejo_formatado": formatar_moeda_br(comp_desejo),
                "pct_urgencia": pct_urgencia,
                "pct_necessidade": pct_necessidade,
                "pct_desejo": pct_desejo,
                "contas": contas,
                "cartoes": cartoes,
            }
        )
    finally:
        conn.close()


@app.post("/api/simulador/config")
async def api_simulador_salvar_config(request: Request):
    conn = conectar_db()
    try:
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            data = await request.json()
        else:
            form = await request.form()
            data = dict(form)

        teto_raw = data.get("teto_orcamento") or data.get("valor") or 0.0
        teto_val = max(0.0, round(converter_valor_monetario(teto_raw), 2))

        cur = conn.cursor()
        cur.execute("""
            INSERT INTO simulador_config (chave, valor)
            VALUES ('teto_orcamento', ?)
            ON CONFLICT(chave) DO UPDATE SET valor = excluded.valor
        """, (f"{teto_val:.2f}",))
        conn.commit()

        return JSONResponse({
            "sucesso": True,
            "teto_orcamento": teto_val,
            "teto_formatado": formatar_moeda_br(teto_val)
        })
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/simulador")
async def api_simulador_criar_item(request: Request):
    conn = conectar_db()
    try:
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            data = await request.json()
        else:
            form = await request.form()
            data = dict(form)

        descricao = str(data.get("descricao") or "").strip()
        if not descricao:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Descrição é obrigatória."})

        valor_raw = data.get("valor_estimado") or data.get("valor") or 0.0
        valor_val = round(converter_valor_monetario(valor_raw), 2)
        if valor_val <= 0:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Valor estimado deve ser maior que zero."})

        tipo = str(data.get("tipo") or "necessidade").strip().lower()
        if tipo not in ("urgencia", "necessidade", "desejo"):
            tipo = "necessidade"

        solicitante = str(data.get("solicitante") or "Carlos").strip()
        if solicitante not in ("Carlos", "Fernanda", "Pedro", "Família", "Outro"):
            solicitante = "Carlos"

        cur = conn.cursor()
        cur.execute("""
            INSERT INTO simulador_itens (descricao, valor_estimado, tipo, solicitante, selecionado, status, criado_em)
            VALUES (?, ?, ?, ?, 1, 'rascunho', datetime('now', 'localtime'))
        """, (descricao, valor_val, tipo, solicitante))
        item_id = cur.lastrowid
        conn.commit()

        return JSONResponse({
            "sucesso": True,
            "item": {
                "id": item_id,
                "descricao": descricao,
                "valor_estimado": valor_val,
                "valor_formatado": formatar_moeda_br(valor_val),
                "tipo": tipo,
                "solicitante": solicitante,
                "selecionado": 1,
                "status": "rascunho"
            }
        })
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/simulador/{item_id}/toggle")
async def api_simulador_toggle(item_id: int):
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, selecionado FROM simulador_itens WHERE id = ?", (item_id,))
        row = cur.fetchone()
        if not row:
            return JSONResponse(status_code=404, content={"sucesso": False, "erro": "Item não encontrado."})

        novo_sel = 0 if row["selecionado"] == 1 else 1
        cur.execute("UPDATE simulador_itens SET selecionado = ? WHERE id = ?", (novo_sel, item_id))
        conn.commit()

        return JSONResponse({
            "sucesso": True,
            "id": item_id,
            "selecionado": novo_sel
        })
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/simulador/{item_id}/editar")
async def api_simulador_editar(item_id: int, request: Request):
    conn = conectar_db()
    try:
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            data = await request.json()
        else:
            form = await request.form()
            data = dict(form)

        descricao = str(data.get("descricao") or "").strip()
        if not descricao:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Descrição é obrigatória."})

        valor_raw = data.get("valor_estimado") or data.get("valor") or 0.0
        valor_val = round(converter_valor_monetario(valor_raw), 2)
        if valor_val <= 0:
            return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Valor estimado deve ser maior que zero."})

        tipo = str(data.get("tipo") or "necessidade").strip().lower()
        if tipo not in ("urgencia", "necessidade", "desejo"):
            tipo = "necessidade"

        solicitante = str(data.get("solicitante") or "Carlos").strip()

        cur = conn.cursor()
        cur.execute("""
            UPDATE simulador_itens
            SET descricao = ?, valor_estimado = ?, tipo = ?, solicitante = ?
            WHERE id = ?
        """, (descricao, valor_val, tipo, solicitante, item_id))
        conn.commit()

        return JSONResponse({
            "sucesso": True,
            "item": {
                "id": item_id,
                "descricao": descricao,
                "valor_estimado": valor_val,
                "valor_formatado": formatar_moeda_br(valor_val),
                "tipo": tipo,
                "solicitante": solicitante
            }
        })
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/simulador/{item_id}/excluir")
async def api_simulador_excluir(item_id: int):
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("DELETE FROM simulador_itens WHERE id = ?", (item_id,))
        conn.commit()
        return JSONResponse({"sucesso": True, "id": item_id})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/simulador/{item_id}/aprovar")
async def api_simulador_aprovar(item_id: int, request: Request):
    conn = conectar_db()
    try:
        content_type = request.headers.get("content-type", "")
        if "application/json" in content_type:
            data = await request.json()
        else:
            form = await request.form()
            data = dict(form)

        cur = conn.cursor()
        cur.execute("SELECT * FROM simulador_itens WHERE id = ?", (item_id,))
        item = cur.fetchone()
        if not item:
            return JSONResponse(status_code=404, content={"sucesso": False, "erro": "Item não encontrado."})

        destino = str(data.get("destino") or "cartao").strip().lower()
        categoria = str(data.get("categoria") or "Outros").strip()
        subcategoria = str(data.get("subcategoria") or "").strip()
        data_transacao = str(data.get("data") or date.today().strftime("%Y-%m-%d")).strip()

        if destino == "cartao":
            cartao_id = int(data.get("cartao_id") or 0)
            if not cartao_id:
                return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Selecione o cartão de crédito."})
            parcelas = int(data.get("parcelas") or 1)
            fatura_destino = str(data.get("fatura_destino") or "atual").strip().lower()

            ok, msg, _ = criar_despesa_cartao(
                conn=conn,
                cartao_id=cartao_id,
                descricao=item["descricao"],
                valor_total=float(item["valor_estimado"]),
                data_compra=data_transacao,
                categoria=categoria,
                subcategoria=subcategoria,
                responsavel=item["solicitante"],
                parcelas=parcelas,
                fatura_destino=fatura_destino
            )
            if not ok:
                return JSONResponse(status_code=400, content={"sucesso": False, "erro": msg})
        else:
            conta_id = int(data.get("conta_id") or 0)
            if not conta_id:
                return JSONResponse(status_code=400, content={"sucesso": False, "erro": "Selecione a conta."})
            pago = 1 if int(data.get("pago") or 0) == 1 else 0

            cur.execute("SELECT nome FROM contas_config WHERE id = ?", (conta_id,))
            row_conta = cur.fetchone()
            nome_conta = row_conta["nome"] if row_conta else "Conta Geral"

            cur.execute("""
                INSERT INTO transacoes (tipo, valor, descricao, categoria, subcategoria, conta_id, conta, pago, data, titular)
                VALUES ('despesa', ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (float(item["valor_estimado"]), item["descricao"], categoria, subcategoria, conta_id, nome_conta, pago, data_transacao, item["solicitante"]))

        # Marcar item como aprovado
        cur.execute("UPDATE simulador_itens SET status = 'aprovado' WHERE id = ?", (item_id,))
        conn.commit()

        return JSONResponse({
            "sucesso": True,
            "mensagem": f"Demanda '{item['descricao']}' aprovada com sucesso!"
        })
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.get("/patrimonio", response_class=HTMLResponse)
async def pagina_patrimonio(request: Request):
    conn = conectar_db()
    try:
        resumo = patrimonio_service.obter_resumo_patrimonial(conn)
        return templates.TemplateResponse(
            request=request,
            name="patrimonio.html",
            context={
                "active_tab": "patrimonio",
                "resumo": resumo,
            },
        )
    finally:
        conn.close()


@app.get("/bens", response_class=HTMLResponse)
async def pagina_bens(request: Request, arquivados: Optional[int] = 0):
    conn = conectar_db()
    try:
        incluir_arq = bool(arquivados == 1)
        resumo = patrimonio_service.obter_resumo_patrimonial(conn)
        bens = patrimonio_service.listar_bens(conn, incluir_arquivados=incluir_arq)
        return templates.TemplateResponse(
            request=request,
            name="bens.html",
            context={
                "active_tab": "bens",
                "bens": bens,
                "incluir_arquivados": incluir_arq,
                "total_bens": resumo["total_bens"],
                "por_tipo": resumo["por_tipo"],
                "por_proprietario": resumo["por_proprietario"],
                "metricas_veiculo_drive": resumo["metricas_veiculo_drive"],
            },
        )
    finally:
        conn.close()


@app.get("/api/patrimonio/bens/{bem_id}")
async def api_obter_bem(bem_id: int):
    conn = conectar_db()
    try:
        bem = patrimonio_service.obter_bem(conn, bem_id)
        if not bem:
            return JSONResponse(status_code=404, content={"sucesso": False, "erro": "Bem não encontrado"})
        return JSONResponse(bem)
    finally:
        conn.close()


@app.post("/api/patrimonio/bens")
async def api_criar_bem(request: Request):
    dados = await request.json()
    conn = conectar_db()
    try:
        bem_id = patrimonio_service.criar_bem(conn, dados)
        return JSONResponse({"sucesso": True, "id": bem_id})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/patrimonio/bens/{bem_id}/editar")
async def api_editar_bem(bem_id: int, request: Request):
    dados = await request.json()
    conn = conectar_db()
    try:
        ok = patrimonio_service.atualizar_bem(conn, bem_id, dados)
        if not ok:
            return JSONResponse(status_code=404, content={"sucesso": False, "erro": "Bem não encontrado"})
        return JSONResponse({"sucesso": True})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/patrimonio/bens/{bem_id}/status")
async def api_status_bem(bem_id: int, request: Request):
    dados = await request.json()
    novo_status = dados.get("status", "ativo")
    conn = conectar_db()
    try:
        ok = patrimonio_service.alterar_status_bem(conn, bem_id, novo_status)
        return JSONResponse({"sucesso": ok})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/patrimonio/bens/{bem_id}/avaliacoes")
async def api_nova_avaliacao_bem(bem_id: int, request: Request):
    dados = await request.json()
    valor = float(dados.get("valor_estimado", 0))
    data_av = dados.get("data_avaliacao")
    obs = dados.get("observacoes")
    conn = conectar_db()
    try:
        ok = patrimonio_service.registrar_nova_avaliacao(conn, bem_id, valor, data_av, obs)
        return JSONResponse({"sucesso": ok})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()



# =====================================================================
# ROTAS DE OBJETIVOS E FINALIDADES DOS COFRINHOS (ETAPA 2)
# =====================================================================
import objetivos_service


@app.get("/objetivos", response_class=HTMLResponse)
async def pagina_objetivos(request: Request, status: Optional[str] = None):
    conn = conectar_db()
    try:
        filtro = status if status and status != "todos" else None
        objetivos = objetivos_service.listar_objetivos(conn, status_filtro=filtro)
        cofrinhos = objetivos_service.listar_cofrinhos(conn)
        dividas = objetivos_service.listar_dividas_disponiveis(conn)
        
        obj_ativos = [o for o in objetivos if o["status"] == "ativo"]
        total_destinado = sum(o["saldo_destinado"] for o in obj_ativos)
        total_alvo = sum(o["valor_alvo"] for o in obj_ativos if o["valor_alvo"])
        total_alcancados = len([o for o in objetivos if o["atingiu_alvo"] or o["status"] == "alcancado"])
        
        return templates.TemplateResponse(
            request=request,
            name="objetivos.html",
            context={
                "active_tab": "objetivos",
                "objetivos": objetivos,
                "cofrinhos": cofrinhos,
                "dividas": dividas,
                "status_filtro": status or "todos",
                "total_objetivos_ativos": len(obj_ativos),
                "total_destinado": total_destinado,
                "total_alvo": total_alvo,
                "total_alcancados": total_alcancados,
                "tipos_objetivo": objetivos_service.TIPOS_OBJETIVO,
                "finalidades_cofrinho": objetivos_service.FINALIDADES_COFRINHO,
            },
        )
    finally:
        conn.close()


@app.get("/api/objetivos/{objetivo_id}")
async def api_obter_objetivo(objetivo_id: int):
    conn = conectar_db()
    try:
        obj = objetivos_service.obter_objetivo(conn, objetivo_id)
        if not obj:
            return JSONResponse(status_code=404, content={"erro": "Objetivo não encontrado"})
        return JSONResponse(obj)
    finally:
        conn.close()


@app.post("/api/objetivos")
async def api_criar_objetivo(request: Request):
    dados = await request.json()
    conn = conectar_db()
    try:
        novo_id = objetivos_service.criar_objetivo(conn, dados)
        return JSONResponse({"sucesso": True, "id": novo_id})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/objetivos/{objetivo_id}/editar")
async def api_editar_objetivo(objetivo_id: int, request: Request):
    dados = await request.json()
    conn = conectar_db()
    try:
        objetivos_service.atualizar_objetivo(conn, objetivo_id, dados)
        return JSONResponse({"sucesso": True})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/objetivos/{objetivo_id}/status")
async def api_alterar_status_objetivo(objetivo_id: int, request: Request):
    dados = await request.json()
    novo_status = dados.get("status", "ativo")
    conn = conectar_db()
    try:
        objetivos_service.alterar_status_objetivo(conn, objetivo_id, novo_status)
        return JSONResponse({"sucesso": True})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/objetivos/{objetivo_id}/excluir")
async def api_excluir_objetivo(objetivo_id: int):
    conn = conectar_db()
    try:
        objetivos_service.excluir_objetivo(conn, objetivo_id)
        return JSONResponse({"sucesso": True})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/cofrinhos/{cofrinho_id}/finalidade")
async def api_atualizar_finalidade_cofrinho(cofrinho_id: int, request: Request):
    dados = await request.json()
    finalidade = dados.get("finalidade", "outro")
    conn = conectar_db()
    try:
        objetivos_service.atualizar_finalidade_cofrinho(conn, cofrinho_id, finalidade)
        return JSONResponse({"sucesso": True, "finalidade": finalidade})
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()



@app.post("/api/pagamento/desfazer/{transacao_id}")
@app.post("/api/contas_pagar/desfazer/{transacao_id}")
@app.post("/api/estorno/{transacao_id}")
async def api_desfazer_pagamento(transacao_id: int, request: Request):
    """
    Reverte o pagamento de uma conta de forma auditável e segura:
    - Retorna a transação para o status 'pendente' (pago = 0)
    - Limpa data_liquidacao
    - Cancela o registro de pagamento em pagamentos_despesas (cancelado = 1)
    - Recompõe o saldo bancário da conta debitada
    - Recalcula e retorna os novos totais e saldos para atualização reativa da UI
    """
    conn = conectar_db()
    try:
        motivo = "Desfazer pagamento solicitado pelo usuário"
        try:
            payload = await request.json()
            if payload.get("motivo"):
                motivo = str(payload["motivo"]).strip()
        except Exception:
            pass

        res = saldo_service.desfazer_pagamento_transacao(conn, transacao_id, motivo=motivo)
        
        # Recalcular saldos e métricas consolidadas após a reversão
        dados = coletar_dados_dashboard()
        contas_atualizadas = [
            {
                "id": c["id"],
                "nome": c["nome"],
                "saldo_atual": c["saldo_atual"],
                "saldo_formatado": formatar_moeda_br(c["saldo_atual"])
            }
            for c in dados["contas"]
        ]

        is_receita = (res.get("tipo") == "receita")
        termo_acao = "Recebimento" if is_receita else "Pagamento"
        efeito_saldo = "deduzido do saldo de caixa" if is_receita else "recomposto no saldo"
        msg_retorno = f"{termo_acao} de '{res['descricao']}' revertido com sucesso! O valor de {formatar_moeda_br(res['valor_estornado'])} foi {efeito_saldo}."

        return {
            "sucesso": True,
            "mensagem": msg_retorno,
            "tipo": res.get("tipo", "despesa"),
            "transacao_id": transacao_id,
            "status": "pendente",
            "valor_estornado": res["valor_estornado"],
            "conta_id": res["conta_id"],
            "novo_saldo_caixa": formatar_moeda_br(dados["saldo_caixa"]),
            "contas": contas_atualizadas,
            "novos_totais": {
                "despesa_mensal": formatar_moeda_br(dados["despesa_mensal"]),
                "despesas_pagas": formatar_moeda_br(dados["despesas_pagas"]),
                "despesas_pendentes": formatar_moeda_br(dados["despesas_pendentes"]),
                "saldo_caixa": formatar_moeda_br(dados["saldo_caixa"]),
                "tot_vence_hoje": formatar_moeda_br(dados["tot_vence_hoje"]),
                "qtd_vence_hoje": len(dados["vence_hoje"]),
                "tot_atrasadas": formatar_moeda_br(dados["tot_atrasadas"]),
                "qtd_atrasadas": len(dados["atrasadas"]),
                "tot_prox7": formatar_moeda_br(dados["tot_prox7"]),
                "qtd_prox7": dados["qtd_prox7"],
                "contas": contas_atualizadas
            }
        }
    except Exception as e:
        return JSONResponse(status_code=400, content={"sucesso": False, "erro": str(e)})
    finally:
        conn.close()


if __name__ == "__main__":
    import uvicorn
    print("🚀 Iniciando Servidor Web PWA em http://localhost:8000 ...")
    uvicorn.run("web_app:app", host="0.0.0.0", port=8000, reload=True)


# =============================================================================
# ROTAS DO BOTÃO GLOBAL "+": TRANSFERÊNCIAS E RECORRÊNCIAS
# =============================================================================

@app.post("/api/transferencias")
async def api_criar_transferencia(
    conta_origem_id: Any = Form(...),
    conta_destino_id: Any = Form(...),
    valor: Any = Form(...),
    data: str = Form(...),
    descricao: Optional[str] = Form("")
):
    """
    Executa transferência financeira interna entre contas de saldo:
    - Debita a conta de origem e credita a conta de destino.
    - Afeta o saldo bancário de cada conta, mas anula-se no saldo consolidado livre.
    - Não gera duplicidade de receita ou despesa externa.
    """
    valor_num = converter_valor_monetario(valor)
    if valor_num <= 0:
        return JSONResponse(status_code=400, content={"status": "erro", "sucesso": False, "erro": "Valor deve ser maior que zero."})

    conn = conectar_db()
    try:
        cid_orig, cnome_orig = resolver_conta_bancaria(conn, conta_origem_id)
        cid_dest, cnome_dest = resolver_conta_bancaria(conn, conta_destino_id)

        if int(cid_orig) == int(cid_dest):
            return JSONResponse(status_code=400, content={"status": "erro", "sucesso": False, "erro": "Conta de origem e conta de destino não podem ser a mesma."})

        desc = (descricao or f"Transferência de {cnome_orig} para {cnome_dest}").strip()
        data_efetiva = str(data)[:10]

        cur = conn.cursor()
        cur.execute("""
            INSERT INTO transacoes (data, descricao, valor, tipo, categoria, conta, conta_id, conta_destino_id, pago, afeta_saldo_bancario, data_liquidacao)
            VALUES (?, ?, ?, 'transferencia', 'Transferência Interna', ?, ?, ?, 1, 1, ?)
        """, (data_efetiva, desc, valor_num, cnome_orig, cid_orig, cid_dest, data_efetiva))
        conn.commit()

        res_saldo = saldo_service.calcular_saldo_consolidado(conn)
        return {
            "status": "sucesso",
            "sucesso": True,
            "mensagem": f"Transferência de {formatar_moeda_br(valor_num)} de {cnome_orig} para {cnome_dest} realizada com sucesso!",
            "saldo_consolidado": float(res_saldo.get("saldo_consolidado", 0.0))
        }
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"status": "erro", "sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.post("/api/recorrencias")
async def api_criar_recorrencia(
    descricao: str = Form(...),
    categoria: str = Form(...),
    valor: Any = Form(...),
    dia_vencimento: int = Form(...),
    conta: str = Form("Mercado Pago"),
    meses_duracao: int = Form(12),
    data_inicio: Optional[str] = Form(None)
):
    """
    Cadastra uma despesa recorrente mensal com vencimentos programados para os próximos meses:
    - Gera as ocorrências pendentes na tabela transações.
    - Permite controle determinístico sem estimativas fictícias.
    """
    valor_num = converter_valor_monetario(valor)
    if valor_num <= 0:
        return JSONResponse(status_code=400, content={"status": "erro", "sucesso": False, "erro": "Valor deve ser maior que zero."})

    dia = max(1, min(31, int(dia_vencimento)))
    meses = max(1, min(36, int(meses_duracao)))

    hoje = date.today()
    if data_inicio and len(str(data_inicio).strip()) >= 7:
        try:
            p = str(data_inicio).strip().split("-")
            ano_ini = int(p[0])
            mes_ini = int(p[1])
        except Exception:
            ano_ini, mes_ini = hoje.year, hoje.month
    else:
        ano_ini, mes_ini = hoje.year, hoje.month

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cid, cnome = resolver_conta_bancaria(conn, conta)

        inseridas = 0
        ano_corrente, mes_corrente = ano_ini, mes_ini

        for _ in range(meses):
            ultimo_d = calendar.monthrange(ano_corrente, mes_corrente)[1]
            d_efetivo = min(dia, ultimo_d)
            dt_str = f"{ano_corrente}-{mes_corrente:02d}-{d_efetivo:02d}"

            # Verifica se já existe transação idêntica no mês para evitar duplicação
            cur.execute("""
                SELECT COUNT(*) FROM transacoes
                WHERE LOWER(TRIM(descricao)) = LOWER(TRIM(?))
                  AND tipo = 'despesa'
                  AND data LIKE ?
            """, (descricao.strip(), f"{ano_corrente}-{mes_corrente:02d}-%"))
            if cur.fetchone()[0] == 0:
                cur.execute("""
                    INSERT INTO transacoes (data, descricao, valor, tipo, categoria, conta, conta_id, pago, status_pagamento)
                    VALUES (?, ?, ?, 'despesa', ?, ?, ?, 0, 'pendente')
                """, (dt_str, descricao.strip(), valor_num, categoria.strip(), cnome, cid))
                inseridas += 1

            # Avança mês
            if mes_corrente == 12:
                mes_corrente = 1
                ano_corrente += 1
            else:
                mes_corrente += 1

        conn.commit()
        return {
            "status": "sucesso",
            "sucesso": True,
            "mensagem": f"Regra recorrente '{descricao.strip()}' cadastrada com sucesso! {inseridas} parcelas mensais programadas.",
            "qtd_inseridas": inseridas
        }
    except Exception as e:
        conn.rollback()
        return JSONResponse(status_code=500, content={"status": "erro", "sucesso": False, "erro": str(e)})
    finally:
        conn.close()


@app.get("/api/recorrencias/listar")
async def api_listar_recorrencias():
    """Retorna lista consolidada de despesas recorrentes ativas e regras aprovadas do Oikos Pessoal."""
    conn = conectar_db()
    try:
        cur = conn.cursor()
        hoje_str = date.today().strftime("%Y-%m-%d")
        
        # 1. Busca transações recorrentes ou repetidas pendentes no banco
        cur.execute("""
            SELECT descricao, categoria, COALESCE(subcategoria, '') as subcategoria, valor, conta, 
                   grupo_parcelamento, COUNT(*) as qtd_futuras, MIN(data) as proximo_vencimento
            FROM transacoes
            WHERE tipo = 'despesa' AND (pago = 0 OR pago IS NULL) AND data >= ?
            GROUP BY LOWER(TRIM(descricao)), valor
            ORDER BY proximo_vencimento ASC
        """, (hoje_str,))
        rows = cur.fetchall()
        
        recorrencias_map = {}
        for r in rows:
            desc = r["descricao"]
            k = desc.lower().strip()
            recorrencias_map[k] = {
                "descricao": desc,
                "categoria": r["categoria"],
                "subcategoria": r["subcategoria"],
                "valor": float(r["valor"] or 0.0),
                "conta": r["conta"],
                "icone_arquivo": resolver_icone_banco(r["conta"] or ""),
                "grupo_parcelamento": r["grupo_parcelamento"],
                "qtd_futuras": r["qtd_futuras"],
                "proximo_vencimento": r["proximo_vencimento"],
                "origem": "banco_ativo"
            }

        # 2. Complementa com as regras cotidianas aprovadas (caso alguma ainda não tenha sido gerada no futuro)
        for rec in RECORRENCIAS_APROVADAS_CONFIG:
            desc_cfg = rec["descricao"]
            k_cfg = desc_cfg.lower().strip()
            if k_cfg not in recorrencias_map:
                # Checa se há alguma fatura histórica ou recente
                cur.execute("""
                    SELECT MIN(data) as prox, COUNT(*) as qtd
                    FROM transacoes
                    WHERE LOWER(TRIM(descricao)) = LOWER(TRIM(?)) AND (pago = 0 OR pago IS NULL) AND data >= ?
                """, (desc_cfg, hoje_str))
                r_db = cur.fetchone()
                prox_venc = r_db["prox"] if (r_db and r_db["prox"]) else f"Todo dia {rec['dia']:02d}"
                qtd_f = r_db["qtd"] if (r_db and r_db["qtd"]) else 12

                recorrencias_map[k_cfg] = {
                    "descricao": desc_cfg,
                    "categoria": rec["categoria"],
                    "subcategoria": rec.get("subcategoria", ""),
                    "valor": float(rec["valor"]),
                    "conta": rec.get("conta", "Mercado Pago"),
                    "icone_arquivo": resolver_icone_banco(rec.get("conta", "Mercado Pago")),
                    "grupo_parcelamento": f"regra_aprovada_dia_{rec['dia']}",
                    "qtd_futuras": qtd_f,
                    "proximo_vencimento": prox_venc,
                    "origem": "regra_aprovada"
                }

        lista_final = sorted(list(recorrencias_map.values()), key=lambda x: str(x.get("proximo_vencimento") or ""))
        return {"sucesso": True, "recorrencias": lista_final}
    finally:
        conn.close()


@app.get("/api/opcoes-transacao-global")
async def api_opcoes_transacao_global():
    """Retorna as opções reais e ativas para alimentar o modal global de transações com IDs e nomes separados de ícones."""
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, nome, tipo, cor, COALESCE(icone, 'carteira.svg') as icone_db FROM contas_config WHERE id NOT IN (SELECT id FROM contas_config WHERE tipo = 'investimento') ORDER BY nome ASC")
        rows_contas = cur.fetchall()
        contas = []
        for r in rows_contas:
            c_dict = dict(r)
            icone_raw = str(c_dict.get("icone_db") or "").strip()
            # Para cofrinhos, preserva o emoji (ex: 🏛️) para exibição elegante no select
            if c_dict.get("tipo") == "cofrinho":
                icone_texto = "🏛️" if icone_raw in ["🏦", "🏛️", "", "carteira.svg", "cofrinho.svg"] else icone_raw
            elif not icone_raw.lower().endswith((".svg", ".png")):
                icone_texto = icone_raw
            else:
                icone_texto = ""

            icone_svg = resolver_icone_banco(c_dict.get("icone_db") or c_dict.get("nome"))
            contas.append({
                "id": c_dict["id"],
                "nome": c_dict["nome"],
                "tipo": c_dict.get("tipo"),
                "cor": c_dict.get("cor"),
                "icone": icone_texto,
                "icone_arquivo": icone_svg,
                "icone_fallback": "banco_default.svg"
            })

        # Buscar Categorias Principais de grupos_categoria e suas subcategorias
        cur.execute("SELECT id, nome, icone, cor, tipo FROM grupos_categoria WHERE ativo = 1 ORDER BY tipo, ordem, nome")
        rows_grupos = cur.fetchall()

        cur.execute("SELECT id, grupo_id, nome, icone FROM subcategorias WHERE ativo = 1 ORDER BY grupo_id, ordem, nome")
        rows_subs = cur.fetchall()

        subs_por_grupo = {}
        for s in rows_subs:
            gid = s["grupo_id"]
            if gid not in subs_por_grupo:
                subs_por_grupo[gid] = []
            subs_por_grupo[gid].append({
                "id": s["id"],
                "nome": s["nome"],
                "icone": s["icone"] or "•"
            })

        cats_desp = []
        cats_rec = []
        mapa_subcategorias = {}
        hierarquia_completa = {"despesa": [], "receita": []}

        for g in rows_grupos:
            g_dict = dict(g)
            g_nome = g_dict["nome"]
            g_tipo = g_dict["tipo"]
            g_subs = subs_por_grupo.get(g_dict["id"], [])
            
            g_item = {
                "id": g_dict["id"],
                "nome": g_nome,
                "icone": g_dict.get("icone") or "📁",
                "cor": g_dict.get("cor") or "#3b82f6",
                "tipo": g_tipo,
                "subcategorias": g_subs
            }

            mapa_subcategorias[g_nome] = [sub["nome"] for sub in g_subs]

            if g_tipo == "despesa":
                cats_desp.append(g_nome)
                hierarquia_completa["despesa"].append(g_item)
            else:
                cats_rec.append(g_nome)
                hierarquia_completa["receita"].append(g_item)

        cur.execute("""
            SELECT id, nome, bandeira, limite_total, dia_fechamento, dia_vencimento,
                   COALESCE(titular, 'Carlos') as titular,
                   COALESCE(cor, '#ea580c') as cor,
                   COALESCE(icone, 'carteira.svg') as icone,
                   COALESCE(ultimos_digitos, '0000') as ultimos_digitos
            FROM cartoes
            ORDER BY nome ASC
        """)
        cartoes = [dict(r) for r in cur.fetchall()]

        return {
            "sucesso": True,
            "hoje": date.today().strftime("%Y-%m-%d"),
            "contas": contas,
            "categorias_despesa": cats_desp,
            "categorias_receita": cats_rec,
            "mapa_subcategorias": mapa_subcategorias,
            "categorias_hierarquia": hierarquia_completa,
            "cartoes": cartoes
        }
    finally:
        conn.close()


# ==========================================
# ROTAS DE CONCILIAÇÃO BANCÁRIA & EXTRATOS
# ==========================================

@app.get("/conciliacao", response_class=HTMLResponse)
async def rota_conciliacao(request: Request):
    """Página de conciliação bancária, importação assistida e visão anual de cobertura."""
    return templates.TemplateResponse(
        request=request,
        name="conciliacao.html",
        context={"request": request, "active_tab": "conciliacao"}
    )


@app.get("/api/conciliacao/demo_novembro")
async def api_conciliacao_demo_novembro():
    """Retorna a prévia do extrato de novembro (28 movimentações) para visualização assistida e testes."""
    csv_path = r"c:\Users\carlo\Downloads\Extrato novembro.csv"
    if not os.path.exists(csv_path):
        raise HTTPException(status_code=404, detail="Arquivo Extrato novembro.csv não encontrado.")
    with open(csv_path, "rb") as f:
        csv_bytes = f.read()
    conn = conectar_db()
    try:
        previa = conciliacao_service.processar_previa_importacao(
            csv_bytes, "Extrato novembro.csv", "Mercado Pago", conn
        )
        return previa
    finally:
        conn.close()


@app.post("/api/conciliacao/upload")
async def api_conciliacao_upload(
    arquivo: UploadFile = File(...),
    conta: str = Form("Mercado Pago")
):
    """Recebe o arquivo CSV do extrato bancário e gera a prévia assistida com matching inteligente sem gravar no banco definitivo."""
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
    """Salva a prévia como um lote pendente em lotes_importacao e lote_itens_conciliacao sem alterar transações."""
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
    """Aplica o lote de conciliação de forma atômica no banco de dados."""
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
    """Reverte um lote importado, removendo transações geradas e desfazendo vínculos com segurança."""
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
    """Retorna o histórico de todos os lotes de importação."""
    conn = conectar_db()
    try:
        conciliacao_service.inicializar_tabelas_conciliacao(conn)
        cur = conn.cursor()
        cur.execute("""
            SELECT id, arquivo_nome, hash_arquivo, banco_ou_conta, periodo_inicio, periodo_fim,
                   total_linhas, total_creditos, total_debitos, saldo_inicial, saldo_final,
                   status, data_importacao
            FROM lotes_importacao
            ORDER BY id DESC
        """)
        cols = [d[0] for d in cur.description]
        lotes = [dict(zip(cols, r)) for r in cur.fetchall()]
        return {"sucesso": True, "lotes": lotes}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


@app.get("/api/conciliacao/visao_anual")
async def api_conciliacao_visao_anual(ano: Optional[int] = Query(2026)):
    """Retorna os dados da Visão Anual e Cobertura de Extratos (Etapa 5)."""
    conn = conectar_db()
    try:
        conciliacao_service.inicializar_tabelas_conciliacao(conn)
        dados = conciliacao_service.obter_visao_anual_cobertura(ano or 2026, conn)
        return dados
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    finally:
        conn.close()


# =========================================================================
# ROTAS DE GESTÃO DE CATEGORIAS & SUBCATEGORIAS (ORGANIZZE / HIERÁRQUICO)
# =========================================================================

@app.get("/relatorios", response_class=HTMLResponse)
async def rota_relatorios():
    """Redireciona para o módulo de relatórios e planejamento operacional."""
    return RedirectResponse(url="/planejamento", status_code=302)


@app.get("/categorias", response_class=HTMLResponse)
async def rota_gerenciar_categorias(request: Request):
    """Página principal de gerenciamento de Categorias Principais e Subcategorias."""
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("""
            SELECT g.id, g.nome, g.tipo, COALESCE(g.icone, '📁') as icone, COALESCE(g.cor, '#3b82f6') as cor, g.ordem, g.ativo,
                   (SELECT COUNT(*) FROM transacoes t WHERE t.grupo_id = g.id OR t.categoria = g.nome) as total_transacoes
            FROM grupos_categoria g
            WHERE g.ativo = 1
            ORDER BY g.tipo, g.ordem, g.nome
        """)
        grupos = [dict(r) for r in cur.fetchall()]

        cur.execute("""
            SELECT s.id, s.grupo_id, s.nome, COALESCE(s.icone, '•') as icone, s.ordem, s.ativo,
                   (SELECT COUNT(*) FROM transacoes t WHERE t.subcategoria_id = s.id OR t.subcategoria = s.nome) as total_transacoes
            FROM subcategorias s
            WHERE s.ativo = 1
            ORDER BY s.grupo_id, s.ordem, s.nome
        """)
        subs = [dict(r) for r in cur.fetchall()]

        subs_por_grupo = {}
        for s in subs:
            gid = s["grupo_id"]
            if gid not in subs_por_grupo:
                subs_por_grupo[gid] = []
            subs_por_grupo[gid].append(s)

        despesas = []
        receitas = []
        for g in grupos:
            g["subcategorias"] = subs_por_grupo.get(g["id"], [])
            g["total_subs"] = len(g["subcategorias"])
            if g["tipo"] == "receita":
                receitas.append(g)
            else:
                despesas.append(g)

        return templates.TemplateResponse(
            request=request,
            name="categorias.html",
            context={
                "active_tab": "categorias",
                "despesas": despesas,
                "receitas": receitas,
                "total_categorias_despesa": len(despesas),
                "total_categorias_receita": len(receitas)
            }
        )
    finally:
        conn.close()


@app.get("/api/categorias")
async def api_listar_categorias():
    """Retorna a hierarquia completa de categorias e subcategorias em JSON."""
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id, nome, tipo, icone, cor, ordem, ativo FROM grupos_categoria WHERE ativo = 1 ORDER BY tipo, ordem, nome")
        grupos = [dict(r) for r in cur.fetchall()]

        cur.execute("SELECT id, grupo_id, nome, icone, ordem, ativo FROM subcategorias WHERE ativo = 1 ORDER BY grupo_id, ordem, nome")
        subs = [dict(r) for r in cur.fetchall()]

        subs_por_grupo = {}
        for s in subs:
            gid = s["grupo_id"]
            if gid not in subs_por_grupo:
                subs_por_grupo[gid] = []
            subs_por_grupo[gid].append(s)

        for g in grupos:
            g["subcategorias"] = subs_por_grupo.get(g["id"], [])

        return {"sucesso": True, "categorias": grupos}
    finally:
        conn.close()


@app.post("/api/categorias")
async def api_criar_categoria(payload: dict = Body(...)):
    """Cria uma nova categoria pai."""
    nome = (payload.get("nome") or "").strip()
    tipo = payload.get("tipo") or "despesa"
    icone = (payload.get("icone") or "📁").strip()
    cor = (payload.get("cor") or "#3b82f6").strip()

    if not nome:
        raise HTTPException(status_code=400, detail="Nome da categoria é obrigatório.")

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id FROM grupos_categoria WHERE LOWER(nome) = LOWER(?)", (nome,))
        if cur.fetchone():
            return {"sucesso": False, "mensagem": f"A categoria '{nome}' já existe."}

        cur.execute("SELECT COALESCE(MAX(ordem), 0) + 1 FROM grupos_categoria WHERE tipo = ?", (tipo,))
        ordem = cur.fetchone()[0]

        cur.execute("""
            INSERT INTO grupos_categoria (nome, tipo, icone, cor, ordem, ativo)
            VALUES (?, ?, ?, ?, ?, 1)
        """, (nome, tipo, icone, cor, ordem))
        conn.commit()
        novo_id = cur.lastrowid
        return {"sucesso": True, "id": novo_id, "mensagem": "Categoria criada com sucesso!"}
    finally:
        conn.close()


@app.post("/api/categorias/{categoria_id}/editar")
async def api_editar_categoria(categoria_id: int, payload: dict = Body(...)):
    """Edita uma categoria pai existente."""
    nome = (payload.get("nome") or "").strip()
    icone = (payload.get("icone") or "📁").strip()
    cor = (payload.get("cor") or "#3b82f6").strip()
    tipo = payload.get("tipo")

    if not nome:
        raise HTTPException(status_code=400, detail="Nome da categoria é obrigatório.")

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT nome FROM grupos_categoria WHERE id = ?", (categoria_id,))
        cat_atual = cur.fetchone()
        if not cat_atual:
            raise HTTPException(status_code=404, detail="Categoria não encontrada.")

        nome_antigo = cat_atual[0]

        if tipo:
            cur.execute("""
                UPDATE grupos_categoria
                SET nome = ?, icone = ?, cor = ?, tipo = ?
                WHERE id = ?
            """, (nome, icone, cor, tipo, categoria_id))
        else:
            cur.execute("""
                UPDATE grupos_categoria
                SET nome = ?, icone = ?, cor = ?
                WHERE id = ?
            """, (nome, icone, cor, categoria_id))

        # Se o nome foi alterado, atualiza também em transações para consistência
        if nome != nome_antigo:
            cur.execute("UPDATE transacoes SET categoria = ? WHERE categoria = ? OR grupo_id = ?", (nome, nome_antigo, categoria_id))

        conn.commit()
        return {"sucesso": True, "mensagem": "Categoria atualizada com sucesso!"}
    finally:
        conn.close()


@app.post("/api/categorias/{categoria_id}/excluir")
async def api_excluir_categoria(categoria_id: int):
    """Exclui uma categoria pai se não houver lançamentos vinculados."""
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT nome FROM grupos_categoria WHERE id = ?", (categoria_id,))
        cat_atual = cur.fetchone()
        if not cat_atual:
            raise HTTPException(status_code=404, detail="Categoria não encontrada.")

        nome_cat = cat_atual[0]

        cur.execute("SELECT COUNT(*) FROM transacoes WHERE grupo_id = ? OR categoria = ?", (categoria_id, nome_cat))
        total_transacoes = cur.fetchone()[0]
        if total_transacoes > 0:
            return {
                "sucesso": False,
                "mensagem": f"A categoria '{nome_cat}' possui {total_transacoes} lançamento(s) vinculados e não pode ser excluída."
            }

        cur.execute("DELETE FROM subcategorias WHERE grupo_id = ?", (categoria_id,))
        cur.execute("DELETE FROM grupos_categoria WHERE id = ?", (categoria_id,))
        conn.commit()
        return {"sucesso": True, "mensagem": "Categoria excluída com sucesso!"}
    finally:
        conn.close()


@app.post("/api/subcategorias")
async def api_criar_subcategoria(payload: dict = Body(...)):
    """Cria uma nova subcategoria filha vinculada a um grupo."""
    grupo_id = payload.get("grupo_id")
    nome = (payload.get("nome") or "").strip()
    icone = (payload.get("icone") or "•").strip()

    if not grupo_id or not nome:
        raise HTTPException(status_code=400, detail="grupo_id e nome da subcategoria são obrigatórios.")

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT id FROM subcategorias WHERE grupo_id = ? AND LOWER(nome) = LOWER(?)", (grupo_id, nome))
        if cur.fetchone():
            return {"sucesso": False, "mensagem": f"A subcategoria '{nome}' já existe nesta categoria."}

        cur.execute("SELECT COALESCE(MAX(ordem), 0) + 1 FROM subcategorias WHERE grupo_id = ?", (grupo_id,))
        ordem = cur.fetchone()[0]

        cur.execute("""
            INSERT INTO subcategorias (grupo_id, nome, icone, ordem, ativo)
            VALUES (?, ?, ?, ?, 1)
        """, (grupo_id, nome, icone, ordem))
        conn.commit()
        novo_id = cur.lastrowid
        return {"sucesso": True, "id": novo_id, "mensagem": "Subcategoria criada com sucesso!"}
    finally:
        conn.close()


@app.post("/api/subcategorias/{subcategoria_id}/editar")
async def api_editar_subcategoria(subcategoria_id: int, payload: dict = Body(...)):
    """Edita uma subcategoria existente."""
    nome = (payload.get("nome") or "").strip()
    icone = (payload.get("icone") or "•").strip()
    grupo_id = payload.get("grupo_id")

    if not nome:
        raise HTTPException(status_code=400, detail="Nome da subcategoria é obrigatório.")

    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT nome FROM subcategorias WHERE id = ?", (subcategoria_id,))
        sub_atual = cur.fetchone()
        if not sub_atual:
            raise HTTPException(status_code=404, detail="Subcategoria não encontrada.")

        nome_antigo = sub_atual[0]

        if grupo_id:
            cur.execute("""
                UPDATE subcategorias
                SET nome = ?, icone = ?, grupo_id = ?
                WHERE id = ?
            """, (nome, icone, grupo_id, subcategoria_id))
        else:
            cur.execute("""
                UPDATE subcategorias
                SET nome = ?, icone = ?
                WHERE id = ?
            """, (nome, icone, subcategoria_id))

        if nome != nome_antigo:
            cur.execute("UPDATE transacoes SET subcategoria = ? WHERE subcategoria = ? OR subcategoria_id = ?", (nome, nome_antigo, subcategoria_id))

        conn.commit()
        return {"sucesso": True, "mensagem": "Subcategoria atualizada com sucesso!"}
    finally:
        conn.close()


@app.post("/api/subcategorias/{subcategoria_id}/excluir")
async def api_excluir_subcategoria(subcategoria_id: int):
    """Exclui uma subcategoria se não houver lançamentos vinculados."""
    conn = conectar_db()
    try:
        cur = conn.cursor()
        cur.execute("SELECT nome FROM subcategorias WHERE id = ?", (subcategoria_id,))
        sub_atual = cur.fetchone()
        if not sub_atual:
            raise HTTPException(status_code=404, detail="Subcategoria não encontrada.")

        nome_sub = sub_atual[0]

        cur.execute("SELECT COUNT(*) FROM transacoes WHERE subcategoria_id = ? OR subcategoria = ?", (subcategoria_id, nome_sub))
        total_transacoes = cur.fetchone()[0]
        if total_transacoes > 0:
            return {
                "sucesso": False,
                "mensagem": f"A subcategoria '{nome_sub}' possui {total_transacoes} lançamento(s) vinculados e não pode ser excluída."
            }

        cur.execute("DELETE FROM subcategorias WHERE id = ?", (subcategoria_id,))
        conn.commit()
        return {"sucesso": True, "mensagem": "Subcategoria excluída com sucesso!"}
    finally:
        conn.close()


@app.post("/api/sincronizar/mercadopago")
async def api_sincronizar_mercadopago(request: Request):
    """Sincroniza movimentações da conta Mercado Pago (Fernanda) via API oficial."""
    data_inicio = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    data_fim = None
    try:
        body = await request.json()
        if isinstance(body, dict):
            if body.get("data_inicio"):
                data_inicio = str(body["data_inicio"]).strip()[:10]
            if body.get("data_fim"):
                data_fim = str(body["data_fim"]).strip()[:10]
    except Exception:
        pass
    from services.mercadopago_service import sincronizar_mercadopago
    resultado = sincronizar_mercadopago(data_inicio=data_inicio, data_fim=data_fim)
    if resultado.get("status") == "erro":
        return JSONResponse(status_code=500, content=resultado)
    return resultado


@app.post("/api/sincronizar/mercadopago/preview")
async def api_sincronizar_mercadopago_preview(request: Request):
    """Pré-visualiza e cruza movimentações do Mercado Pago com transações manuais existentes."""
    hoje_str = date.today().strftime("%Y-%m-%d")
    data_inicio = hoje_str
    data_fim = hoje_str
    try:
        body = await request.json()
        if isinstance(body, dict):
            if body.get("data_inicio"):
                data_inicio = str(body["data_inicio"]).strip()[:10]
            if body.get("data_fim"):
                data_fim = str(body["data_fim"]).strip()[:10]
    except Exception:
        pass
    from services.mercadopago_service import simular_conciliacao_mp
    resultado = simular_conciliacao_mp(data_inicio=data_inicio, data_fim=data_fim)
    if resultado.get("status") == "erro":
        return JSONResponse(status_code=500, content=resultado)
    return resultado


@app.post("/api/sincronizar/mercadopago/confirmar")
async def api_sincronizar_mercadopago_confirmar(request: Request):
    """Efetiva a importação ou vinculação de itens selecionados no modal de conciliação MP."""
    try:
        body = await request.json()
        itens = body.get("itens") if isinstance(body, dict) else []
    except Exception:
        itens = []
    if not isinstance(itens, list):
        return JSONResponse(status_code=400, content={"status": "erro", "erro": "Lista de itens inválida."})
    from services.mercadopago_service import confirmar_conciliacao_mp
    return confirmar_conciliacao_mp(itens)


@app.post("/api/sincronizar/mercadopago/ajustar-saldo")
async def api_sincronizar_mercadopago_ajustar_saldo(request: Request):
    """Ajusta o saldo da conta Mercado Pago (id=1) para bater exatamente com o saldo real informado."""
    try:
        body = await request.json()
        saldo_real = converter_valor_monetario(body.get("saldo_real"), default=None)
    except Exception:
        saldo_real = None
    if saldo_real is None:
        return JSONResponse(status_code=400, content={"status": "erro", "erro": "Informe um saldo real válido."})
    from services.mercadopago_service import ajustar_saldo_para_mp
    return ajustar_saldo_para_mp(saldo_real)


@app.post("/api/webhooks/mercadopago")
async def api_webhook_mercadopago(request: Request):
    """Recebe notificações de pagamento/movimentação do Mercado Pago e dispara sincronização imediata."""
    payload = {}
    try:
        payload = await request.json()
    except Exception:
        pass

    topic = (
        (payload.get("type") if isinstance(payload, dict) else None)
        or (payload.get("topic") if isinstance(payload, dict) else None)
        or request.query_params.get("type")
        or request.query_params.get("topic")
        or ""
    ).lower()

    if not topic or "payment" in topic or "merchant_order" in topic:
        async def _disparar_sync():
            try:
                from services.mercadopago_service import sincronizar_mercadopago
                data_ini = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
                res = await asyncio.to_thread(sincronizar_mercadopago, data_inicio=data_ini)
                print(
                    f"[MP Webhook] Sync disparado (topic={topic or 'geral'}): status={res.get('status')} importados={res.get('importados', 0)}",
                    flush=True,
                )
            except Exception as e:
                print(f"[MP Webhook] Erro ao sincronizar: {e}", flush=True)

        asyncio.create_task(_disparar_sync())

    return {"status": "ok"}
