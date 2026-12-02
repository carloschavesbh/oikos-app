import sqlite3, sys, json
sys.stdout.reconfigure(encoding='utf-8')

conn = sqlite3.connect('financas_remodelacao.db')
cur = conn.cursor()

def obter_hierarquia_cerbasi(conn):
    c = conn.cursor()
    # Buscar grupos de despesa da tabela grupos_categoria
    c.execute("SELECT id, nome FROM grupos_categoria WHERE tipo = 'despesa' ORDER BY ordem, id")
    grupos = c.fetchall()
    
    hierarquia = {}
    for gid, gnom in grupos:
        c.execute("SELECT nome FROM subcategorias WHERE grupo_id = ? ORDER BY ordem, id", (gid,))
        subs = [r[0] for r in c.fetchall() if r[0]]
        hierarquia[gnom] = subs
        
    # Mapear sinônimos/categorias comuns usadas nos cartões e transações:
    alias_map = {
        "Habitação": hierarquia.get("Habitação", ["Água (Copasa)", "Energia (CEMIG + CEMIG SIM)", "Internet Residencial", "Telefone (Fernanda)", "Manutenção e Reparos", "Outros Habitação"]),
        "Moradia/Habitação": hierarquia.get("Habitação", []),
        "Moradia/Contas": hierarquia.get("Habitação", []),
        "Alimentação": hierarquia.get("Alimentação", ["Supermercado / Feira", "Padaria", "Delivery (iFood / 99Food)"]),
        "Saúde": hierarquia.get("Saúde", ["Medicamentos", "Plano de Saúde", "Médicos / Consultas", "Academia / Wellhub"]),
        "Medicamentos / Saúde": hierarquia.get("Saúde", []),
        "Transporte": ["Combustível", "Manutenção Veículo", "Táxi / Uber", "Estacionamento / Rotativo", "Seguro / IPVA"],
        "Transporte Pessoal": hierarquia.get("Transporte Pessoal", []),
        "Chaves Transportes": hierarquia.get("Chaves Transportes", []),
        "Educação": hierarquia.get("Educação", ["Cursos / TI", "Livros / Assinaturas"]),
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

hier = obter_hierarquia_cerbasi(conn)
print("Total categorias hierárquicas:", len(hier))
for k, v in hier.items():
    print(f"  {k} -> {v[:4]}")
conn.close()

