with open('templates/base.html', 'r', encoding='utf-8') as f:
    text = f.read()

old_block = """  <!-- Aplicação imediata de tema e estado da barra lateral (Anti-FOUC) -->
  <script>
    (function() {
      const theme = localStorage.getItem('oikos-theme') || 'dark';
      if (theme === 'dark') {
        document.documentElement.classList.add('dark');
      } else {
        document.documentElement.classList.remove('dark');
      }"""

new_block = """  <!-- Aplicação imediata de tema e estado da barra lateral (Anti-FOUC) -->
  <script>
    (function() {
      const urlParams = new URLSearchParams(window.location.search);
      const queryTheme = urlParams.get('theme');
      const theme = queryTheme || localStorage.getItem('oikos-theme') || 'dark';
      if (theme === 'dark') {
        document.documentElement.classList.add('dark');
      } else {
        document.documentElement.classList.remove('dark');
      }"""

if old_block in text:
    text = text.replace(old_block, new_block, 1)
    with open('templates/base.html', 'w', encoding='utf-8') as f:
        f.write(text)
    print("Anti-FOUC atualizado com suporte a ?theme=light/dark!")
else:
    print("old_block não encontrado")

