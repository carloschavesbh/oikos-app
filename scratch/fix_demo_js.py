with open('templates/conciliacao.html', 'rb') as f:
    raw = f.read()

content = raw.decode('utf-8').replace('\r\n', '\n')

old_code = """async function carregarDemoNovembro() {
    try {
        const resp = await fetch('/api/conciliacao/demo_novembro');
        if (resp.ok) {
            const data = await resp.json();
            trocarAbaConciliacao('aba-importar');
            exibirPreviaConciliacao(data);
        }
    } catch (e) {
        console.error("Erro ao carregar demo novembro:", e);
    }
}"""

new_code = """async function carregarDemoNovembro() {
    try {
        const resp = await fetch('/api/conciliacao/demo_novembro');
        if (resp.ok) {
            const data = await resp.json();
            dadosPreviaGlobal = data;
            renderizarPrevia(data);
            trocarAbaConciliacao('aba-previa');
        }
    } catch (e) {
        console.error("Erro ao carregar demo novembro:", e);
    }
}"""

assert old_code in content, "old_code não encontrado em templates/conciliacao.html"
content = content.replace(old_code, new_code, 1)

with open('templates/conciliacao.html', 'wb') as f:
    f.write(content.encode('utf-8'))

print("templates/conciliacao.html corrigido com renderizarPrevia!")

