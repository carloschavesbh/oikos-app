import csv
import io
import re
from datetime import datetime

def parse_mercado_pago_csv(conteudo_ou_caminho, conta_destino="Mercado Pago"):
    """
    Parser oficial para extratos CSV do Mercado Pago.
    Formato real:
    INITIAL_BALANCE;CREDITS;DEBITS;FINAL_BALANCE
    12,68;8.048,45;-8.055,94;5,19

    RELEASE_DATE;TRANSACTION_TYPE;REFERENCE_ID;TRANSACTION_NET_AMOUNT;PARTIAL_BALANCE
    01-10-2026;Pagamento Mp*maiskipao;180755388207;-8,00;4,68
    """
    if isinstance(conteudo_ou_caminho, str) and '\n' not in conteudo_ou_caminho and len(conteudo_ou_caminho) < 500:
        with open(conteudo_ou_caminho, 'r', encoding='utf-8', errors='replace') as f:
            texto = f.read()
    else:
        texto = conteudo_ou_caminho

    linhas = [l.strip() for l in texto.splitlines() if l.strip()]
    
    metadata = {}
    transacoes = []
    erros = []
    
    # Bloco 1: Metadados de Saldo
    if len(linhas) >= 2 and 'INITIAL_BALANCE' in linhas[0].upper():
        headers_meta = [h.strip().upper() for h in linhas[0].split(';')]
        valores_meta = [v.strip() for v in linhas[1].split(';')]
        for h, v in zip(headers_meta, valores_meta):
            num = v.replace('.', '').replace(',', '.')
            try:
                metadata[h] = float(num)
            except Exception:
                metadata[h] = v
        inicio_txs = 2
    else:
        inicio_txs = 0

    # Localizar cabeçalho das transações
    idx_header = None
    for i in range(inicio_txs, min(inicio_txs + 5, len(linhas))):
        if 'RELEASE_DATE' in linhas[i].upper() or 'DATA' in linhas[i].upper():
            idx_header = i
            break

    if idx_header is None:
        return {'sucesso': False, 'erro': 'Cabeçalho de transações não encontrado no CSV.'}

    colunas = [c.strip().upper() for c in linhas[idx_header].split(';')]
    col_map = {c: i for i, c in enumerate(colunas)}

    for num_linha, l in enumerate(linhas[idx_header + 1:], start=idx_header + 2):
        partes = [p.strip() for p in l.split(';')]
        if len(partes) < 4:
            erros.append({'linha': num_linha, 'texto': l, 'motivo': 'Menos colunas que o esperado'})
            continue

        raw_data = partes[col_map.get('RELEASE_DATE', 0)]
        descricao = partes[col_map.get('TRANSACTION_TYPE', 1)]
        ref_id = partes[col_map.get('REFERENCE_ID', 2)] if 'REFERENCE_ID' in col_map else ''
        raw_valor = partes[col_map.get('TRANSACTION_NET_AMOUNT', 3)]
        raw_saldo_parcial = partes[col_map.get('PARTIAL_BALANCE', 4)] if 'PARTIAL_BALANCE' in col_map and len(partes) > 4 else None

        # Data: DD-MM-YYYY -> YYYY-MM-DD
        try:
            if '-' in raw_data:
                d_pts = raw_data.split('-')
                if len(d_pts[0]) == 2 and len(d_pts[2]) == 4:
                    data_iso = f"{d_pts[2]}-{d_pts[1]}-{d_pts[0]}"
                else:
                    data_iso = raw_data
            elif '/' in raw_data:
                d_pts = raw_data.split('/')
                data_iso = f"{d_pts[2]}-{d_pts[1]}-{d_pts[0]}"
            else:
                data_iso = raw_data
        except Exception:
            erros.append({'linha': num_linha, 'texto': l, 'motivo': f'Data inválida: {raw_data}'})
            continue

        # Valor: converter de -8,00 ou 21,10 para float
        try:
            val_clean = raw_valor.replace('.', '').replace(',', '.')
            val_num = float(val_clean)
        except Exception:
            erros.append({'linha': num_linha, 'texto': l, 'motivo': f'Valor inválido: {raw_valor}'})
            continue

        tipo = "receita" if val_num > 0 else "despesa"
        valor_abs = abs(val_num)

        saldo_parcial_num = None
        if raw_saldo_parcial:
            try:
                saldo_parcial_num = float(raw_saldo_parcial.replace('.', '').replace(',', '.'))
            except Exception:
                pass

        transacoes.append({
            'linha': num_linha,
            'data': data_iso,
            'descricao': descricao,
            'ref_id': ref_id,
            'valor': valor_abs,
            'tipo': tipo,
            'conta': conta_destino,
            'saldo_parcial': saldo_parcial_num,
            'linha_bruta': l
        })

    return {
        'sucesso': True,
        'metadata': metadata,
        'transacoes': transacoes,
        'erros': erros,
        'total_lidas': len(transacoes),
        'periodo_inicio': min((t['data'] for t in transacoes), default=None),
        'periodo_fim': max((t['data'] for t in transacoes), default=None),
        'soma_creditos': round(sum(t['valor'] for t in transacoes if t['tipo'] == 'receita'), 2),
        'soma_debitos': round(sum(t['valor'] for t in transacoes if t['tipo'] == 'despesa'), 2)
    }

# Teste com o arquivo real
res = parse_mercado_pago_csv(r"c:\Users\carlo\Downloads\extrato outubro Mercado Pago.csv")
print("Sucesso:", res["sucesso"])
print("Metadata:", res["metadata"])
print("Total lidas:", res["total_lidas"])
print("Periodo:", res["periodo_inicio"], "até", res["periodo_fim"])
print("Créditos:", res["soma_creditos"], "| Débitos:", res["soma_debitos"])
print("Erros:", len(res["erros"]))
for t in res["transacoes"][:5]:
    print(" ", t)

