with open('web_app.py', 'r', encoding='utf-8') as f:
    c = f.read()

alvo = '''@app.get("/cartoes", response_class=HTMLResponse)
async def pagina_cartoes(
    request: Request,
    c: Optional[int] = Query(None),
    mes: Optional[int] = Query(None),
    ano: Optional[int] = Query(None)
):
    conn = conectar_db()
    hoje = date.today()

    if ano is None:
        ano = hoje.year
    if mes is None or mes < 1 or mes > 12:
        mes = hoje.month'''

subst = '''@app.get("/cartoes", response_class=HTMLResponse)
async def pagina_cartoes(
    request: Request,
    c: Optional[int] = Query(None),
    mes: Optional[int] = Query(None),
    ano: Optional[int] = Query(None)
):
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
            mes = hoje.month'''

assert alvo in c, 'Alvo exato nao encontrado em web_app.py'
c = c.replace(alvo, subst, 1)

with open('web_app.py', 'w', encoding='utf-8') as f:
    f.write(c)

print('SUCCESS: web_app.py pagina_cartoes atualizado!')

