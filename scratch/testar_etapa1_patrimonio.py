# -*- coding: utf-8 -*-
"""
Testa a rota /patrimonio e os retornos do patrimonio_service em banco temporario.
"""
import os
import shutil
import sqlite3
import web_app

def main():
    temp_db = "scratch/temp_test_patrimonio_etapa1.db"
    shutil.copyfile("financas_remodelacao.db", temp_db)
    
    os.environ["OIKOS_DB_PATH"] = temp_db
    web_app.DB_PATH = temp_db

    conn = sqlite3.connect(temp_db)
    import patrimonio_service
    resumo = patrimonio_service.obter_resumo_patrimonial(conn)
    conn.close()

    print("--- DADOS DE PATRIMÔNIO APURADOS ---")
    print(f"Total Ativos: R$ {resumo['total_ativos']:.2f}")
    print(f"Total Passivos: R$ {resumo['total_passivos']:.2f}")
    print(f"Patrimônio Líquido: R$ {resumo['patrimonio_liquido']:.2f}")
    assert resumo['total_ativos'] == 46189.47, f"Ativos incorretos: {resumo['total_ativos']}"
    assert resumo['total_passivos'] == 2441.01, f"Passivos incorretos: {resumo['total_passivos']}"
    assert resumo['patrimonio_liquido'] == 43748.46, f"Patrimônio líquido incorreto: {resumo['patrimonio_liquido']}"

    print("--- TESTE DE RENDERIZAÇÃO FLASK /patrimonio ---")
    client = web_app.app.test_client()
    resp = client.get("/patrimonio")
    assert resp.status_code == 200, f"Status code esperado 200, obteve {resp.status_code}"
    html = resp.get_data(as_text=True)

    # Validar presença dos elementos chave
    assert "Meu Patrimônio" in html
    assert "Composição dos Ativos" in html
    assert "Composição dos Passivos" in html
    assert "container-graficos-patrimonio" in html
    assert "container-lista-resumida-patrimonio" in html
    assert "card-grupo-bens" in html
    assert "card-grupo-cartoes" in html
    assert "card-grupo-pagaleve" in html
    assert "card-grupo-investimentos" in html
    assert "card-grupo-cofrinhos" in html
    assert "detalhe-explicacao-patrimonio" in html
    
    # Conferir se não há mais a listagem das 17 parcelas soltas na tela
    assert "17 parcelas a vencer cadastradas" in html
    assert "3 obrigação(ões) pendente(s)" in html
    
    print("Sucesso! Todos os elementos da Etapa 1 foram validados com êxito.")

    if os.path.exists(temp_db):
        os.remove(temp_db)

if __name__ == "__main__":
    main()

