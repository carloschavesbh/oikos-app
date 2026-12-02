with open('conciliacao_service.py', 'rb') as f:
    raw = f.read()

content = raw.decode('utf-8').replace('\r\n', '\n')

print("inicializar_tabelas_conciliacao in content:", "def inicializar_tabelas_conciliacao" in content)
print("sugerir_classificacao_e_matching in content:", "def sugerir_classificacao_e_matching" in content)
print("processar_previa_importacao in content:", "def processar_previa_importacao" in content)
print("registrar_lote_pendente in content:", "def registrar_lote_pendente" in content)
print("aplicar_lote_conciliacao in content:", "def aplicar_lote_conciliacao" in content)

