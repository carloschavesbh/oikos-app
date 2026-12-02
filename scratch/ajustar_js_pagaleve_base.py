with open("templates/base.html", "r", encoding="utf-8") as f:
    c = f.read()

target = """          const fd = new FormData();
          fd.append('descricao', desc);
          fd.append('valor_original', valor);
          fd.append('data_compra', data);
          fd.append('titular', titular);
          fd.append('total_parcelas', parcelas);

          const res = await fetch('/api/pagaleve/salvar', { method: 'POST', body: fd });"""

replacement = """          const payload = {
            descricao: desc,
            valor_total: valor,
            valor: valor,
            data_compra: data,
            titular: titular,
            total_parcelas: parseInt(parcelas) || 4
          };

          const res = await fetch('/api/pagaleve/salvar', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
          });"""

if target in c:
    c = c.replace(target, replacement, 1)
    with open("templates/base.html", "w", encoding="utf-8") as f:
        f.write(c)
    print("Base.html ajustado para enviar JSON no Paga Leve!")
else:
    target_crlf = target.replace("\n", "\r\n")
    replacement_crlf = replacement.replace("\n", "\r\n")
    if target_crlf in c:
        c = c.replace(target_crlf, replacement_crlf, 1)
        with open("templates/base.html", "w", encoding="utf-8") as f:
            f.write(c)
        print("Base.html CRLF ajustado!")
    else:
        print("Target não encontrado!")

