def substituir_bloco():
    with open('web_app.py', 'r', encoding='utf-8') as f:
        lines = f.readlines()

    # Localiza '    turno_ativo_json = json.dumps(turno_ativo'
    idx_start = -1
    for i, l in enumerate(lines):
        if 'turno_ativo_json = json.dumps(turno_ativo' in l:
            idx_start = i + 1
            break

    # Localiza '    filtro_ativo = filtro if filtro in periodos_dados else "semana"'
    idx_end = -1
    for i in range(idx_start, len(lines)):
        if 'filtro_ativo = filtro if filtro in periodos_dados else' in lines[i]:
            idx_end = i
            break

    print(f"Linhas a substituir: {idx_start+1} até {idx_end+1}")
    linhas_novas = [
        "\n",
        "    # Indicadores e abastecimentos consolidados\n",
        "    periodos_dados, abastecimentos = calcular_metricas_drive_consolidado(conn, ano=ano, mes=mes)\n",
        "\n"
    ]

    novo_conteudo = lines[:idx_start] + linhas_novas + lines[idx_end:]
    with open('web_app.py', 'w', encoding='utf-8') as f:
        f.writelines(novo_conteudo)

    print("Substituição realizada com sucesso!")

if __name__ == '__main__':
    substituir_bloco()

