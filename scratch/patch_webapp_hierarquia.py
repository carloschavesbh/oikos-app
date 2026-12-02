import sys

with open('web_app.py', 'rb') as f:
    data = f.read()

# 1. Definir função obter_hierarquia_cerbasi e atualizar CATEGORIAS_SUBCATEGORIAS
hierarquia_def = '''def obter_hierarquia_cerbasi(conn):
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


# Estrutura hierárquica Categoria -> Subcategoria (Categorias e subcategorias)'''

is_crlf = b'\r\n' in data
nl = '\r\n' if is_crlf else '\n'

target1 = '# Estrutura hierárquica Categoria -> Subcategoria (Categorias e subcategorias)'
target1_bytes = target1.encode('utf-8')
hierarquia_def_bytes = hierarquia_def.replace('\r\n', '\n').replace('\n', nl).encode('utf-8')

if target1_bytes in data:
    data = data.replace(target1_bytes, hierarquia_def_bytes, 1)
    print("SUCCESS: hierarquia_def injected!")
else:
    print("ERROR: target1 not found!")

with open('web_app.py', 'wb') as f:
    f.write(data)

