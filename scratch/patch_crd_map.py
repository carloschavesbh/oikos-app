path = "templates/cartoes.html"
with open(path, "r", encoding="utf-8") as f:
    text = f.read()

target = """  // Mapa global de compras da fatura para abertura segura sem conflito de aspas
  const COMPRAS_FATURA_MAP = {
    {% for item in crd.compras %}
    "{{ item.id }}": {{ item | tojson }},
    {% endfor %}
  };"""

replacement = """  // Mapa global de compras da fatura para abertura segura sem conflito de aspas
  const COMPRAS_FATURA_MAP = {
    {% if cartao_ativo and cartao_ativo.compras %}
      {% for item in cartao_ativo.compras %}
      "{{ item.id }}": {{ item | tojson }},
      {% endfor %}
    {% elif cartoes and cartoes[0].compras %}
      {% for item in cartoes[0].compras %}
      "{{ item.id }}": {{ item | tojson }},
      {% endfor %}
    {% endif %}
  };"""

if target in text:
    text = text.replace(target, replacement, 1)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print("Sucesso!")
else:
    print("Target nao encontrado!")

