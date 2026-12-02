import asyncio
import sys
import os
sys.path.insert(0, os.path.abspath('.'))
import httpx
from web_app import app, conectar_db

async def executar_bateria_testes():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url='http://test') as client:
        print("\n=== 1. Testando Renderização da Página /drive ===")
        r = await client.get('/drive')
        assert r.status_code == 200, f"Erro status /drive: {r.status_code}"
        html = r.text
        assert "Ações" in html, "Coluna Ações não encontrada no cabeçalho!"
        assert "abrirModalEditarAbastecimento" in html, "Chamada abrirModalEditarAbastecimento ausente!"
        assert "excluirAbastecimento" in html, "Chamada excluirAbastecimento ausente!"
        assert "modal-editar-abastecimento" in html, "Modal de edição ausente!"
        assert "salvarEdicaoAbastecimento" in html, "Função JS salvarEdicaoAbastecimento ausente!"
        print("[OK] Página /drive renderiza perfeitamente com coluna Ações, botões e modal!")

        print("\n=== 2. Testando Edição de Abastecimento (04/11 -> 02/11) ===")
        # Pega dados atuais do abastecimento id=8
        conn = conectar_db()
        cur = conn.cursor()
        cur.execute("SELECT id, data, posto, valor_pago, litros FROM veiculo_abastecimentos WHERE id = 8")
        row8 = cur.fetchone()
        conn.close()
        assert row8 is not None, "Abastecimento id=8 não encontrado no banco!"

        # Altera data de 2026-11-04 para 2026-11-02
        r_edit = await client.post('/api/drive/abastecimentos/8', data={
            "data": "2026-11-02",
            "posto": "Posto Calango Tango",
            "combustivel": "Etanol",
            "litros": "6.68",
            "valor_pago": "27.00",
            "valor_bomba": "30.00",
            "desconto": "3.00",
            "app_desconto": "99 Abastece",
            "conta": "Mercado Pago",
            "hodometro": "187755",
            "observacao": "Economia via 99 Abastece"
        })
        assert r_edit.status_code == 200, f"Erro na edição: {r_edit.status_code} - {r_edit.text}"
        res_edit = r_edit.json()
        assert res_edit.get("sucesso") is True, f"Falha na edição: {res_edit}"

        pd = res_edit.get("periodos_dados")
        assert pd is not None, "periodos_dados ausente na resposta da edição!"

        # Verificação dos filtros de período
        # 1. Hoje (2026-11-04): como foi movido para 02/11, abastecido_real deve ser 0.0
        assert pd["hoje"]["abastecido_real"] == 0.0, f"Hoje deveria ter 0.0 de abastecimento, obteve: {pd['hoje']['abastecido_real']}"
        # 2. Esta Semana (02/11 a 08/11): deve conter o abastecimento de 27.00
        assert pd["semana"]["abastecido_real"] >= 27.0, f"Semana deveria ter >= 27.0, obteve: {pd['semana']['abastecido_real']}"
        # 3. Novembro 2026 (Mês): deve conter os abastecimentos do mês (27.00 + 30.00 = 57.00)
        assert pd["mes"]["abastecido_real"] >= 57.0, f"Mês deveria ter >= 57.0, obteve: {pd['mes']['abastecido_real']}"

        # Verifica sincronização na tabela transacoes
        conn = conectar_db()
        cur = conn.cursor()
        cur.execute("SELECT data, valor, descricao FROM transacoes WHERE id = (SELECT transacao_id FROM veiculo_abastecimentos WHERE id = 8)")
        t_row = cur.fetchone()
        conn.close()
        assert t_row is not None, "Transação vinculada não encontrada!"
        assert t_row[0] == "2026-11-02", f"Data da transação não foi atualizada para 2026-11-02: {t_row[0]}"
        assert t_row[1] == 27.00, f"Valor da transação inconsistente: {t_row[1]}"
        print(f"[OK] Edição para 02/11 confirmada e sincronizada com a transação financeira: {t_row[2]}!")
        print(f"     Filtro 'Hoje': Abastecido R$ {pd['hoje']['abastecido_real']:.2f}")
        print(f"     Filtro 'Esta Semana': Abastecido R$ {pd['semana']['abastecido_real']:.2f}")
        print(f"     Filtro 'Novembro 2026': Abastecido R$ {pd['mes']['abastecido_real']:.2f}")

        print("\n=== 3. Testando Exclusão de Abastecimento ===")
        # Cria um abastecimento temporário
        r_cria = await client.post('/motorista/abastecer', data={
            "data": "2026-11-03",
            "valor_pago": "20.00",
            "litros": "5.00",
            "valor_bomba": "22.00",
            "desconto": "2.00",
            "combustivel": "Etanol",
            "posto": "Posto Temporario Exclusao",
            "conta": "Mercado Pago"
        })
        assert r_cria.status_code == 200, f"Erro ao criar abastecimento temporário: {r_cria.text}"

        conn = conectar_db()
        cur = conn.cursor()
        cur.execute("SELECT id, transacao_id FROM veiculo_abastecimentos WHERE posto = 'Posto Temporario Exclusao' ORDER BY id DESC LIMIT 1")
        row_temp = cur.fetchone()
        conn.close()
        assert row_temp is not None, "Abastecimento temporário não encontrado no banco!"
        temp_id = row_temp[0]
        temp_trans_id = row_temp[1]

        # Executa exclusão
        r_del = await client.post(f'/api/drive/abastecimentos/{temp_id}/excluir')
        assert r_del.status_code == 200, f"Erro ao excluir: {r_del.status_code}"
        res_del = r_del.json()
        assert res_del.get("sucesso") is True, f"Falha na exclusão: {res_del}"
        assert res_del.get("periodos_dados") is not None, "periodos_dados ausente na resposta da exclusão!"

        # Verifica se foi realmente removido de veiculo_abastecimentos e de transacoes
        conn = conectar_db()
        cur = conn.cursor()
        cur.execute("SELECT id FROM veiculo_abastecimentos WHERE id = ?", (temp_id,))
        assert cur.fetchone() is None, "Abastecimento temporário ainda existe em veiculo_abastecimentos!"
        if temp_trans_id:
            cur.execute("SELECT id FROM transacoes WHERE id = ?", (temp_trans_id,))
            assert cur.fetchone() is None, "Transação vinculada ainda existe na tabela transacoes!"
        conn.close()
        print(f"[OK] Abastecimento temporário #{temp_id} e transação #{temp_trans_id} excluídos com sucesso absoluto!")

        print("\n=== TODAS AS VALIDAÇÕES PASSARAM COM 100% DE SUCESSO! ===")

if __name__ == '__main__':
    asyncio.run(executar_bateria_testes())

