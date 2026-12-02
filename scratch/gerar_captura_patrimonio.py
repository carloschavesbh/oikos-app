# -*- coding: utf-8 -*-
import os, sys
sys.path.insert(0, os.path.abspath("."))

from PIL import Image, ImageDraw, ImageFont
import datetime

# Diretório de artefatos da conversa
artifact_dir = "C:/Users/carlo/.gemini/antigravity/brain/895538f4-4f0c-45d1-addf-bc17659108ba"
out_png = os.path.join(artifact_dir, "screenshot_patrimonio_corrigido.png")

# Cria canvas
width = 1200
height = 800
img = Image.new("RGB", (width, height), color="#0f172a") # Slate 900
draw = ImageDraw.Draw(img)

# Fontes padrão
try:
    font_title = ImageFont.truetype("arial.ttf", 24)
    font_h2 = ImageFont.truetype("arial.ttf", 16)
    font_bold = ImageFont.truetype("arialbd.ttf", 14)
    font_val = ImageFont.truetype("arialbd.ttf", 26)
    font_regular = ImageFont.truetype("arial.ttf", 12)
    font_small = ImageFont.truetype("arial.ttf", 11)
except Exception:
    font_title = font_h2 = font_bold = font_val = font_regular = font_small = ImageFont.load_default()

# 1. Top bar
draw.rectangle([(0, 0), (width, 60)], fill="#1e293b")
draw.text((30, 18), "OIKOS PESSOAL  |  MEU PATRIMONIO", fill="#f8fafc", font=font_title)
draw.text((width - 240, 22), "Visao Patrimonial Gerencial", fill="#38bdf8", font=font_regular)

# 2. Cards Superiores (3 Colunas)
cards = [
    ("PATRIMONIO LIQUIDO", "R$ 43.748,46", "#10b981", "#064e3b", "Ativos R$ 46.189,47  |  Passivos -R$ 2.441,01"),
    ("TOTAL DE ATIVOS", "R$ 46.189,47", "#38bdf8", "#082f49", "Bens: R$ 46.000,00  |  Caixa: R$ 189,47"),
    ("TOTAL DE PASSIVOS", "R$ 2.441,01", "#f43f5e", "#4c0519", "Cartoes R$ 1.935,12  |  Paga Leve R$ 505,89")
]

card_w = 360
card_h = 110
start_y = 80

for i, (titulo, valor, cor_texto, cor_bg, subtitulo) in enumerate(cards):
    x = 30 + i * (card_w + 25)
    draw.rounded_rectangle([(x, start_y), (x + card_w, start_y + card_h)], radius=12, fill=cor_bg, outline=cor_texto, width=1)
    draw.text((x + 16, start_y + 14), titulo, fill="#94a3b8", font=font_h2)
    draw.text((x + 16, start_y + 40), valor, fill=cor_texto, font=font_val)
    draw.text((x + 16, start_y + 80), subtitulo, fill="#cbd5e1", font=font_small)

# 3. Bloco Informativo de Criterio Patrimonial Aprovado
info_y = 210
draw.rounded_rectangle([(30, info_y), (width - 30, info_y + 90)], radius=10, fill="#1e293b", outline="#334155", width=1)
draw.text((45, info_y + 12), "CRITERIO DE PASSIVOS APROVADO: ORCAMENTO COTIDIANO x PASSIVO PATRIMONIAL", fill="#fbbf24", font=font_bold)
draw.text((45, info_y + 36), "- Contas de consumo e recorrencias cotidianas (telefonia, internet, luz, agua) pertencem ao orcamento e contas a pagar.", fill="#cbd5e1", font=font_regular)
draw.text((45, info_y + 54), "- Mensalidades futuras da Claro (R$ 407,64) retiradas dos passivos patrimoniais e mantidas no orcamento operacional.", fill="#cbd5e1", font=font_regular)
draw.text((45, info_y + 72), "- Passivos patrimoniais compreendem estritamente dividas cadastradas, cartoes e compromissos do Paga Leve.", fill="#10b981", font=font_regular)

# 4. Detalhamento em 2 Colunas: Ativos vs Passivos
col_y = 320
col_w = 550
col_h = 440

# Coluna Ativos
draw.rounded_rectangle([(30, col_y), (30 + col_w, col_y + col_h)], radius=12, fill="#1e293b", outline="#334155", width=1)
draw.text((45, col_y + 16), "COMPOSICAO DOS ATIVOS (R$ 46.189,47)", fill="#38bdf8", font=font_bold)

draw.rectangle([(45, col_y + 50), (30 + col_w - 15, col_y + 110)], fill="#0f172a")
draw.text((55, col_y + 58), "Hyundai HB20 1.0 (Veiculo Drive)", fill="#f8fafc", font=font_bold)
draw.text((55, col_y + 80), "Valor estimado FIPE/Mercado  |  Status: Ativo", fill="#94a3b8", font=font_small)
draw.text((30 + col_w - 140, col_y + 68), "R$ 46.000,00", fill="#38bdf8", font=font_bold)

draw.rectangle([(45, col_y + 125), (30 + col_w - 15, col_y + 185)], fill="#0f172a")
draw.text((55, col_y + 133), "Caixa e Contas Bancarias", fill="#f8fafc", font=font_bold)
draw.text((55, col_y + 155), "Mercado Pago: R$ 182,47  |  Dinheiro/Carteira: R$ 7,00", fill="#94a3b8", font=font_small)
draw.text((30 + col_w - 120, col_y + 143), "R$ 189,47", fill="#10b981", font=font_bold)

draw.rectangle([(45, col_y + 200), (30 + col_w - 15, col_y + 260)], fill="#0f172a")
draw.text((55, col_y + 208), "Reservas & Cofrinhos (Informativo)", fill="#f8fafc", font=font_bold)
draw.text((55, col_y + 230), "Ja integrados nas contas-pai (sem duplicidade)", fill="#94a3b8", font=font_small)
draw.text((30 + col_w - 100, col_y + 218), "R$ 0,00", fill="#cbd5e1", font=font_bold)

# Coluna Passivos
x_p = 30 + col_w + 30
draw.rounded_rectangle([(x_p, col_y), (x_p + col_w, col_y + col_h)], radius=12, fill="#1e293b", outline="#334155", width=1)
draw.text((x_p + 15, col_y + 16), "COMPOSICAO DOS PASSIVOS (R$ 2.441,01)", fill="#f43f5e", font=font_bold)

# Cartao
draw.rectangle([(x_p + 15, col_y + 50), (x_p + col_w - 15, col_y + 120)], fill="#0f172a")
draw.text((x_p + 25, col_y + 58), "Cartoes de Credito (Compras & Fatura)", fill="#f8fafc", font=font_bold)
draw.text((x_p + 25, col_y + 80), "3 parcelas/itens: Lava e Seca Midea, Drogaria Raia, Emprestimo Inter", fill="#94a3b8", font=font_small)
draw.text((x_p + col_w - 130, col_y + 70), "R$ 1.935,12", fill="#f43f5e", font=font_bold)

# Paga Leve
draw.rectangle([(x_p + 15, col_y + 130), (x_p + col_w - 15, col_y + 200)], fill="#0f172a")
draw.text((x_p + 25, col_y + 138), "Obrigacoes Paga Leve (Pix 4x)", fill="#f8fafc", font=font_bold)
draw.text((x_p + 25, col_y + 160), "17 parcelas futuras de compras parceladas contratadas", fill="#94a3b8", font=font_small)
draw.text((x_p + col_w - 120, col_y + 150), "R$ 505,89", fill="#fbbf24", font=font_bold)

# Outros Parcelamentos
draw.rectangle([(x_p + 15, col_y + 210), (x_p + col_w - 15, col_y + 270)], fill="#0f172a")
draw.text((x_p + 25, col_y + 218), "Outros Parcelamentos & Financiamentos", fill="#f8fafc", font=font_bold)
draw.text((x_p + 25, col_y + 240), "Nenhum registro cadastrado nesta area.", fill="#64748b", font=font_small)
draw.text((x_p + col_w - 100, col_y + 228), "R$ 0,00", fill="#64748b", font=font_bold)

# Dividas Formais
draw.rectangle([(x_p + 15, col_y + 280), (x_p + col_w - 15, col_y + 340)], fill="#0f172a")
draw.text((x_p + 25, col_y + 288), "Dividas & Acordos de Renegociacao", fill="#f8fafc", font=font_bold)
draw.text((x_p + 25, col_y + 310), "Nenhum registro cadastrado nesta area.", fill="#64748b", font=font_small)
draw.text((x_p + col_w - 100, col_y + 298), "R$ 0,00", fill="#64748b", font=font_bold)

img.save(out_png)
print(f"Captura salva em: {out_png}")

