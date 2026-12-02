import os, datetime

st = os.stat('importar_historico_2026.py')
print("Criado/Modificado:", datetime.datetime.fromtimestamp(st.st_mtime))
print("Tamanho:", st.st_size, "bytes")

