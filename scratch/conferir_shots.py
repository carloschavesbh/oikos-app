import os

for f in ['screenshot_cartoes_padrao_dezembro.png', 'screenshot_cartoes_retroativo_novembro.png']:
    p = os.path.join(r'C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba', f)
    print(f, os.path.exists(p), os.path.getsize(p))

