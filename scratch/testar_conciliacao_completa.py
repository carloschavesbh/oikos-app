# -*- coding: utf-8 -*-
import os
import sys
import shutil
import sqlite3

sys.path.insert(0, os.path.abspath("."))

from conciliacao_service import (
    inicializar_tabelas_conciliacao,
    calcular_hash_arquivo,
    processar_previa_importacao,
    registrar_lote_pendente,
    aplicar_lote_conciliacao,
    reverter_lote_conciliacao,
    obter_visao_anual_cobertura
)

CSV_PATH = r"c:\Users\carlo\Downloads\extrato outubro Mercado Pago.csv"
TEMP_DB = r"c:\Users\carlo\Downloads\Gerenciador financeiro\scratch\test_conciliacao_temp.db"
PROD_DB = r"c:\Users\carlo\Downloads\Gerenciador financeiro\financas_remodelacao.db"

def main():
    print("=== TESTE DE CONCILIAÇÃO BANCÁRIA E IMPORTAÇÃO ASSISTIDA ===")
    
    # 1. Criar banco temporário isolado a partir do banco de produção
    if os.path.exists(TEMP_DB):
        os.remove(TEMP_DB)
    shutil.copy2(PROD_DB, TEMP_DB)
    print(f"[1] Banco temporário criado com sucesso em: {TEMP_DB}")

    conn = sqlite3.connect(TEMP_DB)
    inicializar_tabelas_conciliacao(conn)

    # 2. Ler arquivo CSV real
    with open(CSV_PATH, "rb") as f:
        csv_bytes = f.read()

    print(f"[2] Arquivo lido: {len(csv_bytes)} bytes. Hash: {calcular_hash_arquivo(csv_bytes)[:16]}...")

    # 3. Gerar prévia assistida
    previa = processar_previa_importacao(csv_bytes, os.path.basename(CSV_PATH), "Mercado Pago", conn)
    print("\n--- PRÉVIA DO EXTRATO ---")
    print(f"Período: {previa['periodo_inicio']} até {previa['periodo_fim']}")
    print(f"Total de movimentações: {previa['total_transacoes']}")
    print(f"Saldo Inicial: R$ {previa['saldo_inicial']:.2f} | Saldo Final: R$ {previa['saldo_final']:.2f}")
    print(f"Créditos Totais: R$ {previa['creditos_totais']:.2f} | Débitos Totais: R$ {previa['debitos_totais']:.2f}")
    print(f"Sugestões: {previa['contagem_sugestoes']}")

    assert previa["total_transacoes"] > 0, "Deveria ter transações no extrato"

    # Verificar amostras de sugestões
    print("\n--- Amostra de Classificações Sugeridas ---")
    for it in previa["itens"][:12]:
        print(f"Linha {it['linha_num']:>3} | {it['data']} | {it['tipo']:<7} | R$ {it['valor']:>7.2f} | Ação: {it['acao_sugerida']:<13} | Alerta: {it['tipo_alerta']:<20} | Desc: {it['descricao'][:28]}")

    # 4. Registrar lote pendente (Rascunho)
    lote_id = registrar_lote_pendente(previa, conn)
    print(f"\n[4] Lote registrado como pendente: ID #{lote_id}")

    # Verificar se transações continuam inalteradas (1099 registros)
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM transacoes")
    count_antes = cur.fetchone()[0]
    print(f"Total de transações no DB antes de aplicar: {count_antes}")
    assert count_antes == 1099, f"Esperado 1099, obteve {count_antes}"

    # 5. Testar detecção de reenvio do mesmo arquivo
    previa_dup = processar_previa_importacao(csv_bytes, os.path.basename(CSV_PATH), "Mercado Pago", conn)
    print(f"\n[5] Teste de duplicidade: {previa_dup['aviso_duplicidade']}")
    assert previa_dup["aviso_duplicidade"] is not None, "Deveria acusar arquivo duplicado"

    # 6. Aplicar lote com decisões
    cur.execute("SELECT id, acao_sugerida, transacao_id_sugerida, categoria_sugerida, subcategoria_sugerida FROM lote_itens_conciliacao WHERE lote_id = ?", (lote_id,))
    itens_salvos = cur.fetchall()

    decisoes = []
    for item_row in itens_salvos:
        iid, acao, tx_id, cat, subcat = item_row
        decisoes.append({
            "item_id": iid,
            "acao": acao,
            "transacao_id": tx_id,
            "categoria": cat,
            "subcategoria": subcat,
            "motivo": "Aprovado no teste"
        })

    resumo_aplicado = aplicar_lote_conciliacao(lote_id, decisoes, conn)
    print(f"\n[6] Lote #{lote_id} confirmado! Resumo: {resumo_aplicado}")

    cur.execute("SELECT COUNT(*) FROM transacoes")
    count_depois = cur.fetchone()[0]
    print(f"Total de transações no DB após aplicar lote: {count_depois}")
    assert count_depois > count_antes, "Deveriam existir mais transações criadas"

    # 7. Testar Visão Anual e Cobertura (Etapa 5)
    visao = obter_visao_anual_cobertura(2026, conn)
    print("\n--- ETAPA 5: VISÃO ANUAL E COBERTURA DE EXTRATOS (2026) ---")
    print(f"{'Mês':<8} | {'Nome':<10} | {'Realizado':>12} | {'Previsto':>12} | {'Conciliado':>12} | {'Não Concil.':>12} | {'Cobertura':<25}")
    print("-" * 105)
    for m in visao["meses"]:
        print(f"{m['mes']:<8} | {m['nome_mes']:<10} | R$ {m['rec_realizada'] - m['desp_realizada']:>9.2f} | R$ {m['rec_prevista'] - m['desp_prevista']:>9.2f} | R$ {m['total_conciliado']:>9.2f} | R$ {m['total_nao_conciliado']:>9.2f} | {m['status_cobertura']}")

    # 8. Testar reversão do lote
    print("\n[8] Testando Reversão Completa do Lote...")
    resumo_rev = reverter_lote_conciliacao(lote_id, conn)
    print(f"Resultado da Reversão: {resumo_rev}")

    cur.execute("SELECT COUNT(*) FROM transacoes")
    count_pos_reversao = cur.fetchone()[0]
    print(f"Total de transações após reversão: {count_pos_reversao}")
    assert count_pos_reversao == count_antes, f"Esperava voltar a {count_antes}, mas ficou {count_pos_reversao}"

    conn.close()
    # Limpar banco temporário
    if os.path.exists(TEMP_DB):
        os.remove(TEMP_DB)

    print("\n=== TODOS OS TESTES PASSARAM COM 100% DE SUCESSO! ===")

if __name__ == "__main__":
    main()
