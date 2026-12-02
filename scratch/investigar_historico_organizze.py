import sqlite3
import os
import glob
import json

def check_organizze(db_file):
    try:
        conn = sqlite3.connect(db_file)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [r[0] for r in cur.fetchall()]
        results = {'tables': tables}
        
        if 'transacoes' in tables:
            cur.execute("SELECT COUNT(*) FROM transacoes")
            tot = cur.fetchone()[0]
            
            cur.execute("PRAGMA table_info(transacoes)")
            cols = [c["name"] for c in cur.fetchall()]
            
            # Check for organizze keyword in all columns
            text_cols = [c for c in cols if 'id' not in c.lower() or c in ('id_externo', 'origem_id')]
            where_clauses = [f"COALESCE(CAST({c} AS TEXT), '') LIKE '%organizze%'" for c in text_cols]
            query = f"SELECT COUNT(*) FROM transacoes WHERE {' OR '.join(where_clauses)}"
            cur.execute(query)
            org_count = cur.fetchone()[0]
            
            # Check min and max date
            cur.execute("SELECT MIN(data), MAX(data) FROM transacoes")
            min_d, max_d = cur.fetchone()
            
            # Check year distribution
            cur.execute("SELECT SUBSTR(data, 1, 4) as ano, COUNT(*) FROM transacoes GROUP BY ano ORDER BY ano")
            anos = {r["ano"]: r[1] for r in cur.fetchall()}
            
            # Check unique origens
            origens = {}
            for col_cand in ['origem', 'importacao_id', 'fonte', 'grupo_parcelamento']:
                if col_cand in cols:
                    cur.execute(f"SELECT {col_cand}, COUNT(*) FROM transacoes GROUP BY {col_cand}")
                    origens[col_cand] = {str(r[0]): r[1] for r in cur.fetchall()}

            results.update({
                'total_transacoes': tot,
                'contem_organizze': org_count,
                'min_data': min_d,
                'max_data': max_d,
                'distribuicao_anos': anos,
                'origens': origens,
                'colunas': cols
            })
            
        conn.close()
        return results
    except Exception as e:
        return {'error': str(e)}

dbs_to_check = [
    'financas_remodelacao.db',
    'financas_casa.db',
    'financas_casa_backup.db',
    'financas_casa_backup_item_erros_20261102_072354.db',
    'financas_casa_backup_pre_correcao.db',
    'financas_casa_backup_turnos_incorporados_20261021_200941.db',
    'financas_casa_backup_conciliacao_p2_20261021_194410.db',
    'financas_casa_backup_20261020_pre_ajuste_limite.db'
]

for db in dbs_to_check:
    if os.path.exists(db):
        res = check_organizze(db)
        print("="*70)
        print(f"DATABASE: {db} ({os.path.getsize(db)} bytes)")
        print(f"Total: {res.get('total_transacoes')} | Organizze: {res.get('contem_organizze')} | Min: {res.get('min_data')} | Max: {res.get('max_data')}")
        print("Anos:", res.get('distribuicao_anos'))
        if res.get('origens'):
            print("Origens:", res.get('origens'))

