with open('templates/base.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Clean up the head
# Find start of Anti-FOUC
pos_antifouc = content.find("<!-- Aplicação imediata de tema e estado da barra lateral (Anti-FOUC) -->")
pos_fonts = content.find("<!-- Google Fonts: Inter -->")

clean_head_block = """<!-- Aplicação imediata de tema e estado da barra lateral (Anti-FOUC) -->
  <script>
    (function() {
      const theme = localStorage.getItem('oikos-theme') || 'dark';
      if (theme === 'dark') {
        document.documentElement.classList.add('dark');
      } else {
        document.documentElement.classList.remove('dark');
      }
      const isSidebarCollapsed = localStorage.getItem('oikos-sidebar-collapsed') === 'true';
      if (isSidebarCollapsed && window.innerWidth >= 768) {
        document.documentElement.classList.add('sidebar-collapsed');
      }
    })();
  </script>

  <!-- Tailwind CSS CDN -->
  <script src="https://cdn.tailwindcss.com"></script>
  <script>
    tailwind.config = {
      darkMode: 'class',
      theme: {
        extend: {
          colors: {
            brand: {
              dark: '#090d16',
              card: '#0f172a',
              cardHover: '#131e35',
              border: '#1e293b',
              emerald: '#10b981',
              amber: '#f59e0b',
              rose: '#ef4444',
              blue: '#3b82f6'
            }
          }
        }
      }
    };
  </script>

  """

if pos_antifouc != -1 and pos_fonts != -1:
    content = content[:pos_antifouc] + clean_head_block + content[pos_fonts:]
    print("Head limpo com sucesso!")
else:
    print(f"Erro ao localizar bloco do head: pos_antifouc={pos_antifouc}, pos_fonts={pos_fonts}")

with open('templates/base.html', 'w', encoding='utf-8') as f:
    f.write(content)

