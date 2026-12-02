with open("web_app.py", "rb") as f:
    content = f.read()

target = b"lim_disp = max(0.0, lim_total - tot_comprometido) if lim_total > 0 else 0.0\r\n        pct_uso = (tot_comprometido / lim_total * 100.0) if lim_total > 0 else (100.0 if tot_comprometido > 0 else 0.0)"
replacement = b"lim_disp = max(0.0, lim_total - tot_fatura) if lim_total > 0 else 0.0\r\n        pct_uso = (tot_fatura / lim_total * 100.0) if lim_total > 0 else (100.0 if tot_fatura > 0 else 0.0)"

if target in content:
    content = content.replace(target, replacement, 1)
    with open("web_app.py", "wb") as f:
        f.write(content)
    print("Substituição com CRLF realizada com sucesso!")
else:
    # tentar LF
    target_lf = target.replace(b"\r\n", b"\n")
    replacement_lf = replacement.replace(b"\r\n", b"\n")
    if target_lf in content:
        content = content.replace(target_lf, replacement_lf, 1)
        with open("web_app.py", "wb") as f:
            f.write(content)
        print("Substituição com LF realizada com sucesso!")
    else:
        print("Target não encontrado!")

