# -*- coding: utf-8 -*-
with open("templates/lancamentos.html", "r", encoding="utf-8") as f:
    for idx, l in enumerate(f):
        if 'id="form-novo-lancamento"' in l or 'id="select-conta"' in l or 'input-valor' in l:
            print(f"{idx+1}: {l.strip()[:100]}")

