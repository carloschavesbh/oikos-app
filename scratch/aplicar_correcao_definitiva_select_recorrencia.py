# -*- coding: utf-8 -*-
"""
Aplica a correção definitiva da montagem das opções de contas no Modal Global:
1. Formata o texto do <option>:
   - Se for conta com arquivo .svg/.png, NUNCA concatena o nome do arquivo; exibe apenas o nome humano ("99Pay", "Dinheiro / Carteira", "Mercado Pago").
   - Preserva o emoji existente nos cofrinhos (ex: "🏛️ Cofrinho Acordo BV").
   - O value do <option> é estritamente o ID numérico.
2. Na alternância de abas em mudarAbaModalGlobal, assegura que popularSelectsContasGlobal seja mantido sem risco de scripts antigos reinserirem .svg.
"""

path = "templates/base.html"
with open(path, "r", encoding="utf-8") as f:
    content = f.read()

bloco_antigo = """        // Contas (opções limpas sem concatenação de arquivos de ícone no texto)
        const selConta = document.getElementById('global-select-conta');
        const selOrig = document.getElementById('global-select-origem');
        const selDest = document.getElementById('global-select-destino');

        if (selConta && dados.contas) {
          selConta.innerHTML = dados.contas.map(c => `<option value="${c.id}">${c.nome}</option>`).join('');
        }
        if (selOrig && dados.contas) {
          selOrig.innerHTML = dados.contas.map(c => `<option value="${c.id}">${c.nome}</option>`).join('');
        }
        if (selDest && dados.contas) {
          selDest.innerHTML = dados.contas.map((c, i) => `<option value="${c.id}" ${i === 1 ? 'selected' : ''}>${c.nome}</option>`).join('');
        }"""

# Fallback se o comentário for diferente
if bloco_antigo not in content and bloco_antigo.replace("\n", "\r\n") not in content:
    bloco_antigo = """        // Contas
        const selConta = document.getElementById('global-select-conta');
        const selOrig = document.getElementById('global-select-origem');
        const selDest = document.getElementById('global-select-destino');

        if (selConta && dados.contas) {
          selConta.innerHTML = dados.contas.map(c => `<option value="${c.id}">${c.nome}</option>`).join('');
        }
        if (selOrig && dados.contas) {
          selOrig.innerHTML = dados.contas.map(c => `<option value="${c.id}">${c.nome}</option>`).join('');
        }
        if (selDest && dados.contas) {
          selDest.innerHTML = dados.contas.map((c, i) => `<option value="${c.id}" ${i === 1 ? 'selected' : ''}>${c.nome}</option>`).join('');
        }"""

bloco_novo = """        // Montagem das contas preservando emojis de cofrinhos e removendo qualquer resíduo de .svg
        popularSelectsContasGlobal(dados.contas);"""

# Também vamos adicionar as funções auxiliares formatarTextoOpcaoConta, montarOptionsContas e popularSelectsContasGlobal antes de abrirModalTransacaoGlobal
ancora_abrir = "    async function abrirModalTransacaoGlobal(tipo) {"

funcoes_auxiliares = """    function formatarTextoOpcaoConta(c) {
      if (!c) return '';
      // Limpa qualquer nome de arquivo de ícone (.svg/.png) que tenha vazado
      let nome = (c.nome || '').replace(/[\\w\\-]+\\.(svg|png)/gi, '').trim();

      // Cofrinhos: preserva ou insere emoji 🏛️ antes do nome
      if (c.tipo === 'cofrinho') {
        const iconeStr = (c.icone || '').trim();
        const emoji = (iconeStr && !iconeStr.toLowerCase().endsWith('.svg') && !iconeStr.toLowerCase().endsWith('.png')) ? iconeStr : '🏛️';
        if (!nome.startsWith('🏛️') && !nome.startsWith('🏦')) {
          return `${emoji} ${nome}`.trim();
        }
        return nome;
      }

      // Se tiver emoji ou símbolo textual no campo icone (que NÃO seja arquivo de imagem)
      if (c.icone && !c.icone.toLowerCase().endsWith('.svg') && !c.icone.toLowerCase().endsWith('.png')) {
        return `${c.icone} ${nome}`.trim();
      }

      // Contas bancárias tradicionais (Mercado Pago, 99Pay, Carteira): texto exclusivamente amigável
      return nome;
    }

    function popularSelectsContasGlobal(dadosContas) {
      if (!dadosContas || !Array.isArray(dadosContas)) return;
      const selConta = document.getElementById('global-select-conta');
      const selOrig = document.getElementById('global-select-origem');
      const selDest = document.getElementById('global-select-destino');

      const optionsHtml = dadosContas.map(c => {
        const texto = formatarTextoOpcaoConta(c);
        return `<option value="${c.id}">${texto}</option>`;
      }).join('');

      if (selConta) {
        const valAnterior = selConta.value;
        selConta.innerHTML = optionsHtml;
        if (valAnterior && Array.from(selConta.options).some(o => o.value === String(valAnterior))) {
          selConta.value = valAnterior;
        }
      }
      if (selOrig) {
        const valAnterior = selOrig.value;
        selOrig.innerHTML = optionsHtml;
        if (valAnterior && Array.from(selOrig.options).some(o => o.value === String(valAnterior))) {
          selOrig.value = valAnterior;
        }
      }
      if (selDest) {
        const valAnterior = selDest.value;
        selDest.innerHTML = dadosContas.map((c, i) => {
          const texto = formatarTextoOpcaoConta(c);
          return `<option value="${c.id}" ${i === 1 ? 'selected' : ''}>${texto}</option>`;
        }).join('');
        if (valAnterior && Array.from(selDest.options).some(o => o.value === String(valAnterior))) {
          selDest.value = valAnterior;
        }
      }
    }

"""

# No mudarAbaModalGlobal, garante que se cacheOpcoesGlobal existir, os selects de conta continuam consistentes
ancora_mudar_aba = "      const selCat = document.getElementById('global-select-categoria');"
novo_mudar_aba = """      // Garante que o select de contas permaneça limpo e populado ao trocar de aba
      if (cacheOpcoesGlobal && cacheOpcoesGlobal.contas) {
        popularSelectsContasGlobal(cacheOpcoesGlobal.contas);
      }

      const selCat = document.getElementById('global-select-categoria');"""

# Ajuste de CRLF
crlf = "\r\n" in content

if crlf:
    bloco_antigo = bloco_antigo.replace("\n", "\r\n")
    bloco_novo = bloco_novo.replace("\n", "\r\n")
    ancora_abrir = ancora_abrir.replace("\n", "\r\n")
    funcoes_auxiliares = funcoes_auxiliares.replace("\n", "\r\n")
    ancora_mudar_aba = ancora_mudar_aba.replace("\n", "\r\n")
    novo_mudar_aba = novo_mudar_aba.replace("\n", "\r\n")

assert bloco_antigo in content, "bloco_antigo não encontrado"
assert ancora_abrir in content, "ancora_abrir não encontrada"
assert ancora_mudar_aba in content, "ancora_mudar_aba não encontrada"

content = content.replace(ancora_abrir, funcoes_auxiliares + ancora_abrir, 1)
content = content.replace(bloco_antigo, bloco_novo, 1)
content = content.replace(ancora_mudar_aba, novo_mudar_aba, 1)

with open(path, "w", encoding="utf-8") as f:
    f.write(content)

print("templates/base.html atualizado com sucesso!")

