import subprocess
import os

def main():
    path = "templates/base.html"
    with open(path, "r", encoding="utf-8") as f:
        c = f.read()

    hook = """
    document.addEventListener('DOMContentLoaded', () => {
      const p = new URLSearchParams(window.location.search);
      if (p.has('demo_chat')) {
        setTimeout(async () => {
          if (typeof toggleOikosChat === 'function') {
            toggleOikosChat();
            const inp = document.getElementById('oikos-chat-input');
            if (inp) {
              inp.value = p.get('demo_chat') || 'qual meu saldo';
              await enviarMensagemOikosChat();
            }
          }
        }, 300);
      }
    });"""

    marker = "window.executarEnviarMensagemChat = enviarMensagemOikosChat;"
    if marker not in c:
        print("[ERRO] Marker não encontrado!")
        return

    c = c.replace(marker, marker + "\n" + hook, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(c)
    print("[OK] Hook demo_chat adicionado!")

if __name__ == "__main__":
    main()

