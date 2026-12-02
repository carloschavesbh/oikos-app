import sys

def main():
    path = "templates/base.html"
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Localizar e substituir função executarEnviarMensagemChat
    target_fn_start = "async function executarEnviarMensagemChat(e) {"
    target_fn_end = "function escapeHtml(str) {"

    idx_fn_start = content.find(target_fn_start)
    idx_fn_end = content.find(target_fn_end)

    if idx_fn_start == -1 or idx_fn_end == -1:
        print("[ERRO] Bloco executarEnviarMensagemChat não localizado!")
        sys.exit(1)

    new_fn = """async function enviarMensagemOikosChat(e) {
      if (e) e.preventDefault();
      const input = document.getElementById('oikos-chat-input');
      const messagesContainer = document.getElementById('oikos-chat-messages');
      const typingIndicator = document.getElementById('oikos-chat-typing');
      const sendBtn = document.getElementById('oikos-chat-send-btn');
      const btnIcon = document.getElementById('oikos-chat-btn-icon');
      
      const texto = (input?.value || '').trim();
      if (!texto) return;

      // 1. Renderiza mensagem do usuário
      const userBubble = document.createElement('div');
      userBubble.className = 'flex justify-end';
      userBubble.innerHTML = `
        <div class="bg-gradient-to-r from-emerald-600 to-teal-600 text-white rounded-2xl rounded-tr-none px-3.5 py-2 max-w-[85%] leading-relaxed shadow-sm">
          ${escapeHtml(texto)}
        </div>
      `;

      // Insere antes do typingIndicator se ele existir no DOM
      if (typingIndicator && typingIndicator.parentNode === messagesContainer) {
        messagesContainer.insertBefore(userBubble, typingIndicator);
      } else {
        messagesContainer.appendChild(userBubble);
      }

      // Limpa input e bloqueia envio durante a requisição
      input.value = '';
      input.disabled = true;
      if (sendBtn) sendBtn.disabled = true;
      if (btnIcon) btnIcon.textContent = '⏳';
      if (typingIndicator) {
        typingIndicator.classList.remove('hidden');
        messagesContainer.appendChild(typingIndicator); // Mantém sempre no final
      }
      messagesContainer.scrollTop = messagesContainer.scrollHeight;

      try {
        const response = await fetch('/api/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ mensagem: texto })
        });
        
        let data;
        try {
          data = await response.json();
        } catch (jsonErr) {
          throw new Error('Resposta inválida do servidor.');
        }

        if (typingIndicator) typingIndicator.classList.add('hidden');

        if (!response.ok || (data && data.sucesso === false)) {
          // Balão de aviso/erro amigável no chat
          const avisoTexto = (data && (data.erro || data.resposta)) || 'Não foi possível processar seu pedido.';
          const avisoBubble = document.createElement('div');
          avisoBubble.className = 'flex gap-2 items-start';
          avisoBubble.innerHTML = `
            <div class="w-6 h-6 rounded-full bg-amber-500/20 text-amber-600 dark:text-amber-400 flex items-center justify-center text-xs shrink-0 font-bold">
              ⚠️
            </div>
            <div class="bg-amber-50 dark:bg-amber-950/40 text-amber-800 dark:text-amber-200 border border-amber-200 dark:border-amber-800/60 rounded-2xl rounded-tl-none px-3.5 py-2.5 max-w-[85%] leading-relaxed shadow-sm">
              ${escapeHtml(avisoTexto)}
            </div>
          `;
          messagesContainer.appendChild(avisoBubble);
          return;
        }

        // Formata resposta do assistente (quebras de linha e negrito)
        const respostaFormatada = formatarRespostaChat(data.resposta || 'Comando processado com sucesso.');

        let acaoBadgeHtml = '';
        if (data.acao) {
          acaoBadgeHtml = `
            <div class="mt-2 pt-2 border-t border-emerald-500/20 text-[11px] text-emerald-600 dark:text-emerald-400 font-semibold flex items-center gap-1.5">
              <span>✓</span> Lançamento registrado no extrato
            </div>
          `;
          showToast('Assistente Oikos', 'Ação registrada com sucesso!');
        }

        const botBubble = document.createElement('div');
        botBubble.className = 'flex gap-2 items-start';
        botBubble.innerHTML = `
          <div class="w-6 h-6 rounded-full bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 flex items-center justify-center text-xs shrink-0 font-bold">
            🤖
          </div>
          <div class="bg-slate-100 dark:bg-slate-800/90 text-slate-800 dark:text-slate-200 border border-slate-200 dark:border-slate-700/60 rounded-2xl rounded-tl-none px-3.5 py-2.5 max-w-[85%] leading-relaxed shadow-sm">
            <div>${respostaFormatada}</div>
            ${acaoBadgeHtml}
          </div>
        `;
        messagesContainer.appendChild(botBubble);

      } catch (err) {
        if (typingIndicator) typingIndicator.classList.add('hidden');
        const errBubble = document.createElement('div');
        errBubble.className = 'flex gap-2 items-start';
        errBubble.innerHTML = `
          <div class="w-6 h-6 rounded-full bg-rose-500/20 text-rose-500 flex items-center justify-center text-xs shrink-0 font-bold">
            ⚠️
          </div>
          <div class="bg-rose-50 dark:bg-rose-950/40 text-rose-700 dark:text-rose-300 border border-rose-200 dark:border-rose-900/60 rounded-2xl rounded-tl-none px-3.5 py-2.5 max-w-[85%] leading-relaxed shadow-sm">
            ${escapeHtml(err.message || 'Desculpe, ocorreu uma instabilidade ao conectar com o assistente.')}
          </div>
        `;
        messagesContainer.appendChild(errBubble);
      } finally {
        input.disabled = false;
        if (sendBtn) sendBtn.disabled = false;
        if (btnIcon) btnIcon.textContent = '➤';
        input.focus();
        messagesContainer.scrollTop = messagesContainer.scrollHeight;
      }
    }

    // Aliases para compatibilidade total
    window.enviarMensagemOikosChat = enviarMensagemOikosChat;
    window.executarEnviarMensagemChat = enviarMensagemOikosChat;

    """

    content = content[:idx_fn_start] + new_fn + content[idx_fn_end:]

    # 2. Localizar o bloco HTML do chat (#oikos-chat-messages e #oikos-chat-form)
    target_html_old = """        <!-- Mensagens do Chat -->
        <div id="oikos-chat-messages" class="flex-1 p-3 overflow-y-auto space-y-3 text-xs custom-scroll">
          <div class="flex items-start gap-2">
            <div class="w-6 h-6 rounded-full bg-emerald-600/20 text-emerald-600 flex items-center justify-center text-xs shrink-0 mt-0.5">✨</div>
            <div class="bg-slate-100 dark:bg-slate-800 p-2.5 rounded-2xl rounded-tl-none border border-slate-200 dark:border-slate-700/60 text-slate-700 dark:text-slate-200 max-w-[85%]">
              Olá, Carlos! Sou a inteligência do Oikos. Como posso te apoiar nas metas de hoje?
            </div>
          </div>
        </div>
        <!-- Input do Chat -->
        <form id="oikos-chat-form" onsubmit="enviarMensagemOikosChat(event)" class="p-2.5 border-t border-slate-200 dark:border-slate-800 flex items-center gap-1.5 shrink-0 bg-slate-50 dark:bg-slate-950/60">
          <input type="text" id="oikos-chat-input" placeholder="Pergunte sobre seus saldos, metas..." class="flex-1 px-3 py-2 rounded-xl text-xs bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-100 placeholder-slate-400 focus:outline-none focus:ring-1 focus:ring-emerald-500">
          <button type="submit" class="p-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white transition active:scale-95 cursor-pointer">
            ➤
          </button>
        </form>"""

    target_html_new = """        <!-- Mensagens do Chat -->
        <div id="oikos-chat-messages" class="flex-1 p-3 overflow-y-auto space-y-3 text-xs custom-scroll">
          <div class="flex items-start gap-2">
            <div class="w-6 h-6 rounded-full bg-emerald-600/20 text-emerald-600 flex items-center justify-center text-xs shrink-0 mt-0.5">✨</div>
            <div class="bg-slate-100 dark:bg-slate-800 p-2.5 rounded-2xl rounded-tl-none border border-slate-200 dark:border-slate-700/60 text-slate-700 dark:text-slate-200 max-w-[85%]">
              Olá, Carlos! Sou a inteligência do Oikos. Como posso te apoiar nas metas de hoje?
            </div>
          </div>
          <!-- Indicador de Digitando / Pensando -->
          <div id="oikos-chat-typing" class="hidden flex gap-2 items-center text-slate-400 text-xs py-1">
            <div class="w-6 h-6 rounded-full bg-emerald-500/20 text-emerald-600 dark:text-emerald-400 flex items-center justify-center text-xs font-bold shrink-0">
              🤖
            </div>
            <div class="bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700/60 rounded-2xl rounded-tl-none px-3.5 py-1.5 flex items-center gap-2 shadow-sm text-slate-500 dark:text-slate-400">
              <span class="inline-flex gap-1 items-center">
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-bounce"></span>
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-bounce [animation-delay:0.2s]"></span>
                <span class="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-bounce [animation-delay:0.4s]"></span>
              </span>
              <span class="text-[11px] font-medium text-slate-600 dark:text-slate-300">Assistente pensando...</span>
            </div>
          </div>
        </div>
        <!-- Input do Chat -->
        <form id="oikos-chat-form" onsubmit="enviarMensagemOikosChat(event)" class="p-2.5 border-t border-slate-200 dark:border-slate-800 flex items-center gap-1.5 shrink-0 bg-slate-50 dark:bg-slate-950/60">
          <input type="text" id="oikos-chat-input" placeholder="Pergunte sobre seus saldos, metas..." class="flex-1 px-3 py-2 rounded-xl text-xs bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-800 dark:text-slate-100 placeholder-slate-400 focus:outline-none focus:ring-1 focus:ring-emerald-500">
          <button type="submit" id="oikos-chat-send-btn" class="p-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white transition active:scale-95 cursor-pointer" aria-label="Enviar mensagem">
            <span id="oikos-chat-btn-icon">➤</span>
          </button>
        </form>"""

    # Ajuste de CRLF / LF se necessário
    if target_html_old not in content:
        target_html_old_crlf = target_html_old.replace("\n", "\r\n")
        if target_html_old_crlf in content:
            content = content.replace(target_html_old_crlf, target_html_new.replace("\n", "\r\n"), 1)
            print("[OK] HTML do chat substituído com CRLF!")
        else:
            print("[ERRO] HTML do chat não encontrado para substituição!")
            sys.exit(1)
    else:
        content = content.replace(target_html_old, target_html_new, 1)
        print("[OK] HTML do chat substituído com LF!")

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)

    print("[OK] templates/base.html atualizado com sucesso!")

if __name__ == "__main__":
    main()

