import sys

with open('web_app.py', 'rb') as f:
    data = f.read()

# Let's inspect the target in pagina_cartoes:
#         lim_disp = max(0.0, lim_total - tot_fatura) if lim_total > 0 else 0.0
#         pct_uso = (tot_fatura / lim_total * 100.0) if lim_total > 0 else (100.0 if tot_fatura > 0 else 0.0)
#
#         c_info = {
#             "id": cid,

target_cinfo = """        lim_disp = max(0.0, lim_total - tot_fatura) if lim_total > 0 else 0.0
        pct_uso = (tot_fatura / lim_total * 100.0) if lim_total > 0 else (100.0 if tot_fatura > 0 else 0.0)

        c_info = {"""

repl_cinfo = """        lim_disp = max(0.0, lim_total - tot_fatura) if lim_total > 0 else 0.0
        pct_uso = (tot_fatura / lim_total * 100.0) if lim_total > 0 else (100.0 if tot_fatura > 0 else 0.0)
        total_pago = sum(float(it["valor"] or 0.0) for it in compras if it["pago"] == 1)
        total_pendente = sum(float(it["valor"] or 0.0) for it in compras if it["pago"] == 0)
        is_fatura_paga = (len(compras) > 0 and all(it["pago"] == 1 for it in compras) and tot_fatura > 0) or (is_fatura_passada and len(compras) > 0 and total_pendente == 0)

        c_info = {
            "is_fatura_paga": is_fatura_paga,
            "total_pago": total_pago,
            "total_pendente": total_pendente,"""

target_cats = """    cur.execute("SELECT DISTINCT categoria FROM transacoes WHERE tipo = 'despesa' AND categoria IS NOT NULL ORDER BY categoria ASC")
    cats_desp_cartao = [r[0] for r in cur.fetchall() if r[0]]
    if not cats_desp_cartao:
        cats_desp_cartao = list(CATEGORIAS_SUBCATEGORIAS.keys())"""

repl_cats = """    hierarquia_cerbasi = obter_hierarquia_cerbasi(conn)
    # Lista de categorias ordenadas sem duplicações em maiúsculo
    cats_desp_cartao = sorted([k for k in hierarquia_cerbasi.keys() if k.upper() != k or k in ['Pedro']])"""

target_ctx = """            "categorias_subcategorias": CATEGORIAS_SUBCATEGORIAS,
            "responsaveis": ["Carlos", "Fernanda", "Pedro", "Família", "Outro"],"""

repl_ctx = """            "categorias_subcategorias": hierarquia_cerbasi,
            "categorias_subcategorias_json": json.dumps(hierarquia_cerbasi, ensure_ascii=False),
            "is_fatura_paga": cartao_ativo.get("is_fatura_paga", False) if cartao_ativo else False,
            "responsaveis": ["Carlos", "Fernanda", "Pedro", "Família", "Outro"],"""

is_crlf = b'\r\n' in data
nl = '\r\n' if is_crlf else '\n'

def patch_block(src_bytes, tgt, rep):
    tgt_b = tgt.replace('\r\n', '\n').replace('\n', nl).encode('utf-8')
    rep_b = rep.replace('\r\n', '\n').replace('\n', nl).encode('utf-8')
    if tgt_b in src_bytes:
        print("MATCH FOUND FOR BLOCK!")
        return src_bytes.replace(tgt_b, rep_b, 1)
    else:
        print("BLOCK NOT FOUND!")
        return src_bytes

data = patch_block(data, target_cinfo, repl_cinfo)
data = patch_block(data, target_cats, repl_cats)
data = patch_block(data, target_ctx, repl_ctx)

with open('web_app.py', 'wb') as f:
    f.write(data)

