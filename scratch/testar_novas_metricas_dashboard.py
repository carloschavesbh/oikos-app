import os
import sys
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
import sqlite3
import datetime
from decimal import Decimal
import saldo_service

def testar_novas_metricas():
    conn = sqlite3.connect("financas_remodelacao.db")
    conn.row_factory = sqlite3.Row
    hoje = datetime.date(2026, 11, 2)
    hoje_str = hoje.strftime("%Y-%m-%d")
    inicio_mes = "2026-11-01"
    fim_mes = "2026-11-30"

    # 1. Evolução do Saldo: 7 dias de histórico + hoje + 7 dias de projeção
    saldo_hoje = float(saldo_service.calcular_saldo_consolidado(conn, data_referencia=hoje_str)["saldo_consolidado"])
    
    historico = []
    for i in range(7, 0, -1):
        dt = hoje - datetime.timedelta(days=i)
        dt_s = dt.strftime("%Y-%m-%d")
        s = float(saldo_service.calcular_saldo_consolidado(conn, data_referencia=dt_s)["saldo_consolidado"])
        historico.append({"data": dt.strftime("%d/%m"), "data_completa": dt_s, "saldo": s, "tipo": "realizado"})
    
    historico.append({"data": hoje.strftime("%d/%m"), "data_completa": hoje_str, "saldo": saldo_hoje, "tipo": "hoje"})

    # Projeção futura
    cur = conn.cursor()
    cur.execute("""
        SELECT data, tipo, valor FROM transacoes
        WHERE data > ? AND data <= ? AND (pago = 0 OR pago IS NULL)
        ORDER BY data ASC
    """, (hoje_str, (hoje + datetime.timedelta(days=7)).strftime("%Y-%m-%d")))
    pendentes_futuras = cur.fetchall()

    saldo_proj = saldo_hoje
    projecao = []
    # Agrupa por dia para a projeção
    dias_futuros = [(hoje + datetime.timedelta(days=i)) for i in range(1, 8)]
    for df in dias_futuros:
        df_s = df.strftime("%Y-%m-%d")
        movs = [p for p in pendentes_futuras if p["data"] == df_s]
        for m in movs:
            v = float(m["valor"] or 0.0)
            if m["tipo"] == "receita":
                saldo_proj += v
            elif m["tipo"] == "despesa":
                saldo_proj -= v
        projecao.append({"data": df.strftime("%d/%m"), "data_completa": df_s, "saldo": round(saldo_proj, 2), "tipo": "projetado"})

    print("--- 1. Evolução do Saldo ---")
    print(f"Saldo hoje: R$ {saldo_hoje:.2f}")
    print("Histórico (7 dias):", [(h["data"], h["saldo"]) for h in historico])
    print("Projeção (7 dias):", [(p["data"], p["saldo"]) for p in projecao])

    # 2. Entradas do Mês (recebidas) e Segregação
    cur.execute("""
        SELECT id, data, descricao, categoria, valor, conta
        FROM transacoes
        WHERE tipo = 'receita' AND pago = 1 AND data >= ? AND data <= ?
        ORDER BY data DESC
    """, (inicio_mes, fim_mes))
    rec_rows = cur.fetchall()
    
    total_receitas = sum(float(r["valor"] or 0.0) for r in rec_rows)
    trabalho_total = 0.0
    emprestimos_total = 0.0
    outras_total = 0.0
    detalhes_entradas = []

    for r in rec_rows:
        v = float(r["valor"] or 0.0)
        desc = (r["descricao"] or "").lower()
        cat = (r["categoria"] or "").lower()
        if any(k in desc or k in cat for k in ["salário", "salario", "pró-labore", "pro-labore", "99", "uber", "turno", "chave"]):
            tipo_rec = "trabalho"
            trabalho_total += v
        elif any(k in desc or k in cat for k in ["empréstimo", "emprestimo", "financiamento", "crédito", "credito"]):
            tipo_rec = "emprestimo"
            emprestimos_total += v
        else:
            tipo_rec = "outras"
            outras_total += v
        detalhes_entradas.append({
            "id": r["id"],
            "data": r["data"],
            "descricao": r["descricao"],
            "categoria": r["categoria"],
            "valor": v,
            "conta": r["conta"],
            "tipo_classificacao": tipo_rec
        })

    print("\n--- 2. Entradas do Mês ---")
    print(f"Total recebido: R$ {total_receitas:.2f} (Trabalho: R$ {trabalho_total:.2f}, Empréstimos: R$ {emprestimos_total:.2f}, Outras: R$ {outras_total:.2f})")

    # 3. Gastos por Categoria (Pagas vs Cadastradas)
    PALETA_CORES = [
        "#0284c7", "#0d9488", "#10b981", "#f59e0b", "#f97316",
        "#ef4444", "#8b5cf6", "#ec4899", "#64748b", "#a855f7"
    ]

    def agrupar_categorias(filtro_pago=None):
        sql = "SELECT categoria, SUM(valor) as total, COUNT(*) as qtd FROM transacoes WHERE tipo = 'despesa' AND data >= ? AND data <= ?"
        params = [inicio_mes, fim_mes]
        if filtro_pago is not None:
            sql += " AND pago = ?"
            params.append(filtro_pago)
        sql += " GROUP BY categoria ORDER BY total DESC"
        cur.execute(sql, params)
        rows = cur.fetchall()
        tot = sum(float(r["total"] or 0.0) for r in rows)
        cats = []
        for i, r in enumerate(rows):
            v = float(r["total"] or 0.0)
            pct = round((v / tot * 100.0), 1) if tot > 0 else 0.0
            cor = PALETA_CORES[i % len(PALETA_CORES)]
            cats.append({
                "categoria": r["categoria"] or "Sem Categoria",
                "valor": v,
                "pct": pct,
                "qtd": r["qtd"],
                "cor": cor
            })
        return {"total": tot, "categorias": cats}

    cats_pagas = agrupar_categorias(filtro_pago=1)
    cats_todas = agrupar_categorias(filtro_pago=None)
    print("\n--- 3. Gastos por Categoria ---")
    print("Pagas:", cats_pagas["total"], len(cats_pagas["categorias"]), "categorias")
    print("Cadastradas:", cats_todas["total"], len(cats_todas["categorias"]), "categorias")

    # 4. Paga Leve Resumo
    cur.execute("""
        SELECT COALESCE(SUM(valor), 0), COUNT(*)
        FROM transacoes
        WHERE grupo_parcelamento IS NOT NULL AND (pago = 0 OR pago IS NULL) AND data >= ? AND data <= ?
    """, (inicio_mes, fim_mes))
    row_pl_mes = cur.fetchone()
    pl_mes_valor = float(row_pl_mes[0] or 0.0)
    pl_mes_qtd = int(row_pl_mes[1] or 0)

    cur.execute("""
        SELECT COALESCE(SUM(valor), 0), COUNT(*)
        FROM transacoes
        WHERE grupo_parcelamento IS NOT NULL AND (pago = 0 OR pago IS NULL)
    """, ())
    row_pl_tot = cur.fetchone()
    pl_total_valor = float(row_pl_tot[0] or 0.0)
    pl_total_qtd = int(row_pl_tot[1] or 0)

    print("\n--- 4. Paga Leve ---")
    print(f"Paga Leve Mês: {pl_mes_qtd} parcelas somando R$ {pl_mes_valor:.2f}")
    print(f"Paga Leve Total Aberto: {pl_total_qtd} parcelas somando R$ {pl_total_valor:.2f}")

    conn.close()

if __name__ == "__main__":
    testar_novas_metricas()
