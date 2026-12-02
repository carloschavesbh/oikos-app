import re
from typing import Any

def formatar_moeda_br(valor: Any) -> str:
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

def formatar_horas_br(val) -> str:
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
    if val is None or val == "":
        return "0,0%"
    try:
        f = float(val)
        return f"{f:.1f}".replace(".", ",") + "%"
    except Exception:
        return f"{val}%"

# Testes
print(formatar_moeda_br(189.47))
print(formatar_moeda_br("189.47"))
print(formatar_moeda_br("R$ 189,47"))
print(formatar_moeda_br("R$ R$ 189,47"))
print(formatar_horas_br(4.0))
print(formatar_horas_br("4.0h"))
print(formatar_pct_br(3.4))
print(formatar_pct_br(100))

