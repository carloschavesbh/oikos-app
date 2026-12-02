def ajustar_turnos():
    with open('web_app.py', 'r', encoding='utf-8') as f:
        text = f.read()

    old_snippet = '''    cur.execute("""
        SELECT id, data, hora_inicio, hora_fim, km, ganho_bruto, combustivel, horas, status_turno
        FROM veiculo_turnos
        ORDER BY data DESC, id DESC
    """)
    turnos = []
    for r in cur.fetchall():
        turnos.append({
            "id": r["id"],
            "data": str(r["data"])[:10],
            "km": float(r["km"] or 0.0),
            "ganho_bruto": float(r["ganho_bruto"] or 0.0),
            "combustivel": float(r["combustivel"] or 0.0),
            "horas": float(r["horas"] or 0.0),
            "status_turno": str(r["status_turno"] or "FINALIZADO")
        })'''

    new_snippet = '''    if turnos is None:
        cur.execute("""
            SELECT id, data, horas, km, ganho_bruto, combustivel, status_turno
            FROM turnos
            ORDER BY data DESC, id DESC
        """)
        turnos = []
        for r in cur.fetchall():
            turnos.append({
                "id": r["id"],
                "data": str(r["data"])[:10],
                "km": float(r["km"] or 0.0),
                "ganho_bruto": float(r["ganho_bruto"] or 0.0),
                "combustivel": float(r["combustivel"] or 0.0),
                "horas": float(r["horas"] or 0.0),
                "status_turno": str(r["status_turno"] or "FINALIZADO")
            })'''

    old_def = 'def calcular_metricas_drive_consolidado(conn, ano=None, mes=None):'
    new_def = 'def calcular_metricas_drive_consolidado(conn, turnos=None, ano=None, mes=None):'

    text = text.replace(old_def, new_def)
    text = text.replace(old_snippet, new_snippet)

    # E na chamada dentro de pagina_motorista:
    old_call = 'periodos_dados, abastecimentos = calcular_metricas_drive_consolidado(conn, ano=ano, mes=mes)'
    new_call = 'periodos_dados, abastecimentos = calcular_metricas_drive_consolidado(conn, turnos=turnos, ano=ano, mes=mes)'
    text = text.replace(old_call, new_call)

    with open('web_app.py', 'w', encoding='utf-8') as f:
        f.write(text)

    print("Query de turnos corrigida em calcular_metricas_drive_consolidado!")

if __name__ == '__main__':
    ajustar_turnos()

