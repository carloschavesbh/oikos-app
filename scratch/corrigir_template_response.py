with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

target = '''        return templates.TemplateResponse(
            "categorias.html",
            {
                "request": request,
                "active_tab": "categorias",
                "despesas": despesas,
                "receitas": receitas,
                "total_categorias_despesa": len(despesas),
                "total_categorias_receita": len(receitas)
            }
        )'''

replacement = '''        return templates.TemplateResponse(
            request=request,
            name="categorias.html",
            context={
                "active_tab": "categorias",
                "despesas": despesas,
                "receitas": receitas,
                "total_categorias_despesa": len(despesas),
                "total_categorias_receita": len(receitas)
            }
        )'''

if target in text:
    new_text = text.replace(target, replacement, 1)
    with open('web_app.py', 'w', encoding='utf-8') as f:
        f.write(new_text)
    print("Corrigido com sucesso em web_app.py!")
else:
    print("Target nao encontrado!")

