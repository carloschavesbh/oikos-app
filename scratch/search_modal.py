import glob

for fpath in glob.glob('templates/**/*.html', recursive=True):
    with open(fpath, encoding='utf-8') as f:
        content = f.read()
    if 'abrirModalLancamento' in content:
        print('Encontrado em:', fpath)

