import sys
sys.stdout.reconfigure(encoding='utf-8')

with open('web_app.py', 'r', encoding='utf-8') as f:
    text = f.read()

idx = text.find('CATEGORIAS_SUBCATEGORIAS: Dict[str, List[str]]')
print(text[idx:idx+1500])
