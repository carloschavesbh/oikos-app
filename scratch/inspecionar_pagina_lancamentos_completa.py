with open('web_app.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

inicio = -1
fim = -1
for i, l in enumerate(lines):
    if '@app.get("/lancamentos"' in l:
        inicio = i
    if inicio != -1 and 'return templates.TemplateResponse(' in l and i > inicio + 100:
        # encontrar fechamento da função
        for j in range(i, i + 50):
            if lines[j].strip().startswith(')'):
                fim = j
                break
        break

print(f"pagina_lancamentos vai da linha {inicio+1} até {fim+1}")
with open('scratch/bloco_lancamentos_original.py', 'w', encoding='utf-8') as f_out:
    f_out.writelines(lines[inicio:fim+1])
print("Salvo em scratch/bloco_lancamentos_original.py")

