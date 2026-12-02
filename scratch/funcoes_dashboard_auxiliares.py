import os
import sys
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)
import sqlite3
import datetime
import calendar
import math
from typing import Dict, Any, List
import saldo_service

PALETA_CORES_CATEGORIA = [
    "#0284c7", "#0d9488", "#10b981", "#f59e0b", "#f97316",
    "#ef4444", "#8b5cf6", "#ec4899", "#64748b", "#a855f7"
]

def calcular_curva_saldo_dashboard(conn: sqlite3.Connection, hoje: datetime.date) -> Dict[str, Any]:
    hoje_str = hoje.strftime("%Y-%m-%d")
    res_hoje = saldo_service.calcular_saldo_consolidado(conn, data_referencia=hoje_str)
    saldo_hoje = float(res_hoje.get("saldo_consolidado", 0.0))
    
    pontos = []
    # 7 dias de histórico
    for i in range(7, 0, -1):
        dt = hoje - datetime.timedelta(days=i)
        dt_s = dt.strftime("%Y-%m-%d")
        try:
            s = float(saldo_service.calcular_saldo_consolidado(conn, data_referencia=dt_s).get("saldo_consolidado", 0.0))
        except Exception:
            s = saldo_hoje
        pontos.append({
            "data": dt.strftime("%d/%m"),
            "data_completa": dt_s,
            "saldo": s,
            "tipo": "realizado"
        })
    
    # Ponto de Hoje
    pontos.append({
        "data": hoje.strftime("%d/%m"),
        "data_completa": hoje_str,
        "saldo": saldo_hoje,
        "tipo": "hoje"
    })
    
    # 7 dias de Projeção
    cur = conn.cursor()
    limite_proj = hoje + datetime.timedelta(days=7)
    cur.execute("""
        SELECT data, tipo, valor FROM transacoes
        WHERE data > ? AND data <= ? AND (pago = 0 OR pago IS NULL)
        ORDER BY data ASC
    """, (hoje_str, limite_proj.strftime("%Y-%m-%d")))
    pendentes = cur.fetchall()
    
    saldo_acum = saldo_hoje
    for i in range(1, 8):
        df = hoje + datetime.timedelta(days=i)
        df_s = df.strftime("%Y-%m-%d")
        movs = [p for p in pendentes if p[0] == df_s]
        for m in movs:
            v = float(m[2] or 0.0)
            if m[1] == "receita":
                saldo_acum += v
            elif m[1] == "despesa":
                saldo_acum -= v
        pontos.append({
            "data": df.strftime("%d/%m"),
            "data_completa": df_s,
            "saldo": round(saldo_acum, 2),
            "tipo": "projetado"
        })
        
    valores = [p["saldo"] for p in pontos]
    min_v = min(valores) if valores else 0.0
    max_v = max(valores) if valores else 100.0
    
    return {
        "pontos": pontos,
        "saldo_hoje": saldo_hoje,
        "min_saldo": min_v,
        "max_saldo": max_v,
        "tem_historico": len(pontos) > 1
    }

def calcular_gastos_categoria_rosca(conn: sqlite3.Connection, inicio_mes: str, fim_mes: str) -> Dict[str, Any]:
    cur = conn.cursor()
    
    def apurar(filtro_pago=None):
        sql = """
            SELECT categoria, SUM(valor) as total, COUNT(*) as qtd
            FROM transacoes
            WHERE tipo = 'despesa' AND data >= ? AND data <= ?
        """
        params = [inicio_mes, fim_mes]
        if filtro_pago is not None:
            sql += " AND pago = ?"
            params.append(filtro_pago)
        sql += " GROUP BY categoria ORDER BY total DESC"
        cur.execute(sql, params)
        rows = cur.fetchall()
        tot = sum(float(r[1] or 0.0) for r in rows)
        
        # Gerar fatias SVG da rosca
        categorias = []
        acum_pct = 0.0
        
        for i, r in enumerate(rows):
            val = float(r[1] or 0.0)
            pct = round((val / tot * 100.0), 1) if tot > 0 else 0.0
            cor = PALETA_CORES_CATEGORIA[i % len(PALETA_CORES_CATEGORIA)]
            
            # Cálculo de ângulos para SVG
            start_angle = acum_pct * 3.6
            acum_pct += pct
            end_angle = min(360.0, acum_pct * 3.6)
            
            categorias.append({
                "categoria": r[0] or "Sem Categoria",
                "valor": val,
                "pct": pct,
                "qtd": r[2],
                "cor": cor,
                "start_angle": start_angle,
                "end_angle": end_angle
            })
            
        return {
            "total": tot,
            "categorias": categorias,
            "tem_dados": len(categorias) > 0
        }

    return {
        "pagas": apurar(filtro_pago=1),
        "todas": apurar(filtro_pago=None)
    }

def calcular_detalhamento_entradas_dashboard(conn: sqlite3.Connection, inicio_mes: str, fim_mes: str) -> Dict[str, Any]:
    cur = conn.cursor()
    cur.execute("""
        SELECT id, data, descricao, categoria, valor, conta
        FROM transacoes
        WHERE tipo = 'receita' AND pago = 1 AND data >= ? AND data <= ?
        ORDER BY data DESC
    """, (inicio_mes, fim_mes))
    rows = cur.fetchall()
    
    tot_rec = 0.0
    trabalho = 0.0
    emprestimos = 0.0
    outras = 0.0
    itens = []
    
    for r in rows:
        v = float(r[4] or 0.0)
        tot_rec += v
        desc = (r[2] or "").lower()
        cat = (r[3] or "").lower()
        
        if any(k in desc or k in cat for k in ["salário", "salario", "pró-labore", "pro-labore", "99", "uber", "turno", "chave"]):
            tp = "trabalho"
            trabalho += v
        elif any(k in desc or k in cat for k in ["empréstimo", "emprestimo", "financiamento", "crédito", "credito"]):
            tp = "emprestimo"
            emprestimos += v
        else:
            tp = "outras"
            outras += v
            
        itens.append({
            "id": r[0],
            "data": r[1],
            "descricao": r[2],
            "categoria": r[3],
            "valor": v,
            "conta": r[5],
            "tipo_classificacao": tp
        })
        
    return {
        "total_recebido": tot_rec,
        "trabalho_total": trabalho,
        "emprestimos_total": emprestimos,
        "outras_total": outras,
        "itens": itens,
        "qtd_itens": len(itens)
    }

if __name__ == "__main__":
    conn = sqlite3.connect("financas_remodelacao.db")
    hoje = datetime.date(2026, 11, 2)
    c_saldo = calcular_curva_saldo_dashboard(conn, hoje)
    g_rosca = calcular_gastos_categoria_rosca(conn, "2026-11-01", "2026-11-30")
    d_entradas = calcular_detalhamento_entradas_dashboard(conn, "2026-11-01", "2026-11-30")
    print("Sucesso nas funções auxiliares!")
    print("Curva pontos:", len(c_saldo["pontos"]))
    print("Gastos pagas:", g_rosca["pagas"]["total"], "todas:", g_rosca["todas"]["total"])
    print("Entradas total:", d_entradas["total_recebido"])
    conn.close()
