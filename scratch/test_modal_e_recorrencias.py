import os
import sys
import shutil
import sqlite3
import unittest

sys.path.insert(0, os.path.abspath("."))
from fastapi.testclient import TestClient

# Configura banco temporário isolado
TEST_DB = os.path.abspath("financas_temp_test_modal.db")
if os.path.exists(TEST_DB):
    os.remove(TEST_DB)

# Copia base do banco pessoal para o temporário
shutil.copyfile("financas_remodelacao.db", TEST_DB)
os.environ["OIKOS_DB_PATH"] = TEST_DB

# Importa app após setar variável de ambiente
import web_app

class TestModalERecorrencias(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = TestClient(web_app.app)
        cls.conn = sqlite3.connect(TEST_DB)
        cls.conn.row_factory = sqlite3.Row

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        if os.path.exists(TEST_DB):
            os.remove(TEST_DB)

    def test_01_api_listar_recorrencias(self):
        """Testa se o endpoint /api/recorrencias/listar retorna lista completa e válida."""
        res = self.client.get("/api/recorrencias/listar")
        self.assertEqual(res.status_code, 200)
        data = res.json()
        self.assertTrue(data.get("sucesso"))
        recs = data.get("recorrencias", [])
        self.assertGreater(len(recs), 0)
        
        nomes = [r["descricao"].lower() for r in recs]
        # Verifica se as contas cotidianas essenciais estão presentes
        self.assertTrue(any("copasa" in n for n in nomes))
        self.assertTrue(any("cemig" in n for n in nomes))
        self.assertTrue(any("youcine" in n for n in nomes))
        print(f"[OK] Total de recorrencias listadas: {len(recs)}")

    def test_02_edicao_pontual_somente_esta(self):
        """Testa edição com escopo 'somente_esta' em registro recorrente."""
        cur = self.conn.cursor()
        # Localiza ocorrências da Claro Carlos (série fixa_claro_carlos)
        cur.execute("SELECT id, data, valor, pago FROM transacoes WHERE grupo_parcelamento = 'fixa_claro_carlos' AND pago = 0 ORDER BY data ASC LIMIT 2")
        rows = cur.fetchall()
        self.assertGreaterEqual(len(rows), 2)
        
        id_alvo = rows[0]["id"]
        id_proxima = rows[1]["id"]
        valor_original_prox = rows[1]["valor"]

        # Edita somente a primeira ocorrência alterando valor de 33.97 para 45.00
        payload = {
            "id": id_alvo,
            "data": rows[0]["data"],
            "tipo": "despesa",
            "valor": "45,00",
            "descricao": "Claro Móvel Carlos",
            "categoria": "HABITAÇÃO",
            "subcategoria": "Telefonia / Internet",
            "conta": "Mercado Pago",
            "pago": 0,
            "juros": "0,00",
            "desconto": "0,00",
            "motivo_ajuste": "Ajuste pontual mês",
            "escopo_edicao": "somente_esta"
        }
        res = self.client.post("/api/lancamentos/editar", data=payload)
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json().get("sucesso"))

        # Verifica banco temporário
        cur.execute("SELECT valor FROM transacoes WHERE id = ?", (id_alvo,))
        self.assertAlmostEqual(cur.fetchone()[0], 45.00)

        # Próxima parcela deve continuar com o valor original
        cur.execute("SELECT valor FROM transacoes WHERE id = ?", (id_proxima,))
        self.assertAlmostEqual(cur.fetchone()[0], valor_original_prox)
        print("[OK] Edição pontual (somente_esta) preservou parcelas futuras da série.")

    def test_03_edicao_esta_e_proximas_preserva_pagas(self):
        """Testa edição com escopo 'esta_e_proximas' atualizando futuras pendentes sem alterar pagas."""
        cur = self.conn.cursor()
        cur.execute("SELECT id, data, valor, pago FROM transacoes WHERE grupo_parcelamento = 'fixa_claro_carlos' ORDER BY data ASC")
        todas = cur.fetchall()
        
        # Identifica primeira pendente
        pendentes = [r for r in todas if r["pago"] == 0]
        pagas = [r for r in todas if r["pago"] == 1]
        
        self.assertGreater(len(pendentes), 2)
        id_atual = pendentes[0]["id"]
        dt_atual = pendentes[0]["data"]

        novo_valor = 50.00
        payload = {
            "id": id_atual,
            "data": dt_atual,
            "tipo": "despesa",
            "valor": f"{novo_valor:.2f}".replace(".", ","),
            "descricao": "Claro Móvel Carlos",
            "categoria": "HABITAÇÃO",
            "subcategoria": "Telefonia / Internet",
            "conta": "Mercado Pago",
            "pago": 0,
            "juros": "0,00",
            "desconto": "0,00",
            "motivo_ajuste": "Reajuste série",
            "escopo_edicao": "esta_e_proximas"
        }
        res = self.client.post("/api/lancamentos/editar", data=payload)
        self.assertEqual(res.status_code, 200)
        data_res = res.json()
        self.assertTrue(data_res.get("sucesso"))
        self.assertGreater(data_res.get("qtd_serie_atualizada", 0), 0)

        # Checa que todas as pendentes futuras foram atualizadas
        cur.execute("SELECT valor FROM transacoes WHERE grupo_parcelamento = 'fixa_claro_carlos' AND data >= ? AND (pago = 0 OR pago IS NULL)", (dt_atual,))
        for r in cur.fetchall():
            self.assertAlmostEqual(r[0], novo_valor)

        # Checa que as parcelas PAGAS NÃO foram alteradas
        if pagas:
            for p in pagas:
                cur.execute("SELECT valor FROM transacoes WHERE id = ?", (p["id"],))
                self.assertAlmostEqual(cur.fetchone()[0], p["valor"])
        print("[OK] Edição 'esta_e_proximas' atualizou futuras e preservou parcelas pagas.")

    def test_04_juros_desconto_valor_efetivo(self):
        """Testa inserção com valor-base, juros, desconto e cálculo determinístico."""
        payload = {
            "data": "2026-11-25",
            "tipo": "despesa",
            "valor": "99,90",   # Valor final calculado: 109.90 + 0 - 10.00 = 99.90
            "descricao": "Claro Internet Fibra Teste",
            "categoria": "HABITAÇÃO",
            "subcategoria": "Telefonia / Internet",
            "conta": "Mercado Pago",
            "pago": 0,
            "juros": "0,00",
            "desconto": "10,00",
            "motivo_ajuste": "Desconto pontualidade até o vencimento"
        }
        res = self.client.post("/api/lancamentos", data=payload)
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.json().get("sucesso"))

        cur = self.conn.cursor()
        cur.execute("SELECT valor, juros, desconto, motivo_ajuste FROM transacoes WHERE descricao = 'Claro Internet Fibra Teste'")
        row = cur.fetchone()
        self.assertIsNotNone(row)
        self.assertAlmostEqual(row["valor"], 99.90)
        self.assertAlmostEqual(row["desconto"], 10.00)
        self.assertEqual(row["motivo_ajuste"], "Desconto pontualidade até o vencimento")
        print("[OK] Juros e descontos gravados com integridade e valor efetivo correto.")

    def test_05_pagina_lancamentos_renderiza_modal_corrigido(self):
        """Testa se a página /lancamentos contém os novos elementos de acessibilidade, rolagem e modal."""
        res = self.client.get("/lancamentos?periodo=2026-11")
        self.assertEqual(res.status_code, 200)
        html = res.text

        # Verifica altura máxima e classes de cabeçalho e rodapé fixos
        self.assertIn("max-h-[92vh]", html)
        self.assertIn("overflow-y-auto", html)
        self.assertIn("detalhes-juros-descontos", html)
        self.assertIn("bloco-identificacao-recorrencia", html)
        self.assertIn("escopo-somente-esta", html)
        self.assertIn("escopo-esta-e-proximas", html)
        self.assertIn("escopo-toda-serie", html)
        self.assertIn("btn-submit-lancamento", html)
        print("[OK] Template de /lancamentos renderiza modal com rolagem interna, cabeçalho e rodapé fixos.")

if __name__ == "__main__":
    unittest.main()
