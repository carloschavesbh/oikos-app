# -*- coding: utf-8 -*-
"""
Atualiza planejamento_service.py para incluir o campo 'finalidade' no retorno de obter_cofrinhos.
"""

def main():
    with open('planejamento_service.py', 'r', encoding='utf-8') as f:
        code = f.read()

    target_cols = '''    cols = [r[1] for r in cur.fetchall()]
    tem_cc = "conta_config_id" in cols
    tem_inc = "incluir_saldo_consolidado" in cols'''

    novo_cols = '''    cols = [r[1] for r in cur.fetchall()]
    tem_cc = "conta_config_id" in cols
    tem_inc = "incluir_saldo_consolidado" in cols
    tem_fin = "finalidade" in cols'''

    assert target_cols in code, "target_cols não encontrado"
    code = code.replace(target_cols, novo_cols, 1)

    target_query = '''    if tem_inc:
        query += ", incluir_saldo_consolidado"
    else:
        query += ", 0 as incluir_saldo_consolidado"
    query += " FROM cofrinhos ORDER BY id ASC"'''

    novo_query = '''    if tem_inc:
        query += ", incluir_saldo_consolidado"
    else:
        query += ", 0 as incluir_saldo_consolidado"
    if tem_fin:
        query += ", finalidade"
    else:
        query += ", 'outro' as finalidade"
    query += " FROM cofrinhos ORDER BY id ASC"'''

    assert target_query in code, "target_query não encontrado"
    code = code.replace(target_query, novo_query, 1)

    target_append = '''        res.append({
            "id": cof_id,
            "conta_pai_id": c_pai_id,
            "nome": c_nome,
            "saldo_confirmado": saldo_real,
            "meta_valor": m_val,
            "objetivo": obj,
            "data_atualizacao": dt_at,
            "observacoes": obs,
            "conta_config_id": cc_id,
            "incluir_saldo_consolidado": inc_cons
        })'''

    novo_append = '''        fin = r[10] if len(r) > 10 and r[10] else "outro"
        res.append({
            "id": cof_id,
            "conta_pai_id": c_pai_id,
            "nome": c_nome,
            "saldo_confirmado": saldo_real,
            "meta_valor": m_val,
            "objetivo": obj,
            "data_atualizacao": dt_at,
            "observacoes": obs,
            "conta_config_id": cc_id,
            "incluir_saldo_consolidado": inc_cons,
            "finalidade": fin
        })'''

    assert target_append in code, "target_append não encontrado"
    code = code.replace(target_append, novo_append, 1)

    with open('planejamento_service.py', 'w', encoding='utf-8') as f:
        f.write(code)

    print("planejamento_service.py atualizado com sucesso!")

if __name__ == '__main__':
    main()

