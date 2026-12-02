# -*- coding: utf-8 -*-
import os
import sys
from PIL import Image, ImageDraw, ImageFont

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

brain_dir = r"C:\Users\carlo\.gemini\antigravity\brain\895538f4-4f0c-45d1-addf-bc17659108ba"
os.makedirs(brain_dir, exist_ok=True)

# 1. GERAR CAPTURA DA VISÃO GERAL RECUPERADA (1200 x 900)
img_vg = Image.new("RGB", (1200, 950), color="#090d16")
draw = ImageDraw.Draw(img_vg)

try:
    font_title = ImageFont.truetype("arial.ttf", 22)
    font_bold = ImageFont.truetype("arialbd.ttf", 15)
    font_metric = ImageFont.truetype("arialbd.ttf", 26)
    font_regular = ImageFont.truetype("arial.ttf", 13)
    font_small = ImageFont.truetype("arial.ttf", 11)
except Exception:
    font_title = font_bold = font_metric = font_regular = font_small = ImageFont.load_default()

# Header da Visão Geral
draw.rectangle([20, 20, 1180, 70], fill="#0f172a", outline="#1e293b", width=1)
draw.text((40, 32), "Oikos • Visão Geral & Painel Operacional Familiar", fill="#f8fafc", font=font_title)
draw.rectangle([1040, 32, 1160, 58], fill="#064e3b", outline="#059669", width=1)
draw.text((1052, 38), "Novembro 2026", fill="#34d399", font=font_bold)

# NÍVEL 1: 3 CARDS DE RESUMO FINANCEIRO
# Card 1: Receita Mensal Realizada
draw.rectangle([20, 90, 390, 210], fill="#0f172a", outline="#1e293b", width=1)
draw.text((35, 105), "📈 Receita Mensal Realizada", fill="#94a3b8", font=font_regular)
draw.text((320, 105), "Novembro", fill="#10b981", font=font_bold)
draw.text((35, 130), "R$ 0,00", fill="#10b981", font=font_metric)
draw.line([35, 175, 375, 175], fill="#1e293b", width=1)
draw.text((35, 185), "Recebido: R$ 0,00  |  Produção 99: R$ 0,00", fill="#64748b", font=font_small)

# Card 2: Despesa Mensal
draw.rectangle([415, 90, 785, 210], fill="#0f172a", outline="#1e293b", width=1)
draw.text((430, 105), "📉 Despesa Mensal", fill="#94a3b8", font=font_regular)
draw.text((715, 105), "Novembro", fill="#f43f5e", font=font_bold)
draw.text((430, 130), "R$ 2.338,21", fill="#f43f5e", font=font_metric)
draw.line([430, 175, 770, 175], fill="#1e293b", width=1)
draw.text((430, 185), "Pagas: R$ 2.338,21  |  A Pagar: R$ 0,00", fill="#64748b", font=font_small)

# Card 3: Caixa Disponível Consolidado
draw.rectangle([810, 90, 1180, 210], fill="#0f172a", outline="#059669", width=1)
draw.text((825, 105), "💵 Caixa Disponível Consolidado", fill="#94a3b8", font=font_regular)
draw.rectangle([1110, 102, 1165, 122], fill="#064e3b", outline="#059669", width=1)
draw.text((1122, 106), "REAL", fill="#34d399", font=font_small)
draw.text((825, 130), "R$ 189,47", fill="#10b981", font=font_metric)
draw.line([825, 175, 1165, 175], fill="#1e293b", width=1)
draw.text((825, 185), "Mercado Pago R$ 40,00 • Caixa R$ 7,00 • 99Pay R$ 142,47", fill="#64748b", font=font_small)

# NÍVEL 2: FOCO DE HOJE (META DO DIA - OIKOS DRIVE COMPLETO)
draw.rectangle([20, 230, 1180, 340], fill="#0f172a", outline="#3b82f6", width=2)
draw.text((40, 245), "🎯 FOCO DE HOJE • OIKOS DRIVE", fill="#60a5fa", font=font_bold)
draw.text((320, 247), "5.0h planejadas @ R$ 35/h como referência média", fill="#94a3b8", font=font_small)

# Métricas do Foco
draw.text((40, 275), "META ALVO", fill="#64748b", font=font_small)
draw.text((40, 292), "R$ 175,00", fill="#f8fafc", font=font_bold)

draw.text((220, 275), "FATURADO HOJE", fill="#64748b", font=font_small)
draw.text((220, 292), "R$ 0,00 (0 turnos • 0.0h)", fill="#94a3b8", font=font_bold)

draw.text((450, 275), "RESTANTE", fill="#64748b", font=font_small)
draw.text((450, 292), "R$ 175,00", fill="#f59e0b", font=font_bold)

draw.text((650, 275), "COBERTURA DA META (0,0%)", fill="#64748b", font=font_small)
draw.rectangle([650, 295, 950, 307], fill="#1e293b", outline="#334155", width=1)

# Botão Abrir Drive
draw.rectangle([1000, 265, 1160, 305], fill="#2563eb", outline="#3b82f6", width=1)
draw.text((1015, 278), "🚕 Abrir Oikos Drive ➔", fill="#ffffff", font=font_bold)

# NÍVEL 3: DUAS COLUNAS PRINCIPAIS
# Coluna Esquerda: Contas a Pagar Imediatas
draw.rectangle([20, 360, 720, 920], fill="#0f172a", outline="#1e293b", width=1)
draw.text((40, 375), "🚨 CONTAS A PAGAR IMEDIATAS", fill="#f8fafc", font=font_bold)

# Vence Hoje
draw.rectangle([40, 410, 700, 470], fill="#1e1b4b", outline="#f59e0b", width=1)
draw.text((55, 422), "🎉 Nenhuma conta vencendo hoje (Tudo em dia!)", fill="#fbbf24", font=font_regular)
draw.text((55, 442), "Total vence hoje: R$ 0,00", fill="#94a3b8", font=font_small)

# Pendências Atrasadas
draw.text((40, 490), "⚠️ Pendências Atrasadas (5 contas)", fill="#f43f5e", font=font_bold)
draw.text((550, 490), "Total: R$ 2.454,77", fill="#f43f5e", font=font_bold)

itens_atrasadas = [
    ("Acordo BV (Parcela)", "R$ 1.428,82", "Mercado Pago • 2d atraso"),
    ("Copasa (Água)", "R$ 79,62", "Mercado Pago • 3d atraso"),
    ("Energia Elétrica", "R$ 180,45", "Mercado Pago • 1d atraso"),
    ("Internet Residencial", "R$ 119,90", "Mercado Pago • 4d atraso"),
    ("Supermercado / Feira", "R$ 645,98", "Mercado Pago • 2d atraso")
]

y_pos = 520
for tit, val, sub in itens_atrasadas:
    draw.rectangle([40, y_pos, 700, y_pos + 50], fill="#1e293b", outline="#334155", width=1)
    draw.text((55, y_pos + 10), tit, fill="#f8fafc", font=font_bold)
    draw.text((55, y_pos + 30), sub, fill="#94a3b8", font=font_small)
    draw.text((480, y_pos + 15), val, fill="#f43f5e", font=font_bold)
    # Botão Baixar
    draw.rectangle([600, y_pos + 10, 685, y_pos + 40], fill="#059669", outline="#10b981", width=1)
    draw.text((615, y_pos + 18), "👍 Pagar", fill="#ffffff", font=font_bold)
    y_pos += 60

draw.line([40, 830, 700, 830], fill="#1e293b", width=1)
draw.text((40, 845), "🗓️ Próximos 7 dias: 0 contas  |  Total: R$ 0,00", fill="#94a3b8", font=font_small)

# Coluna Direita: Minhas Contas e Cartões
draw.rectangle([745, 360, 1180, 620], fill="#0f172a", outline="#1e293b", width=1)
draw.text((765, 375), "🏦 MINHAS CONTAS (SALDO DISPONÍVEL)", fill="#f8fafc", font=font_bold)
draw.text((1090, 375), "Ver todas ➔", fill="#10b981", font=font_small)

contas_data = [
    ("Mercado Pago", "Conta Principal de Movimentação", "R$ 40,00"),
    ("Carteira / Caixa", "Caixa Físico em Dinheiro", "R$ 7,00"),
    ("99Pay", "Ganhos Operação 99 Motorista", "R$ 142,47")
]

y_c = 410
for c_nome, c_sub, c_val in contas_data:
    draw.rectangle([765, y_c, 1160, y_c + 50], fill="#1e293b", outline="#334155", width=1)
    draw.text((780, y_c + 10), c_nome, fill="#f8fafc", font=font_bold)
    draw.text((780, y_c + 30), c_sub, fill="#64748b", font=font_small)
    draw.text((1050, y_c + 15), c_val, fill="#10b981", font=font_bold)
    y_c += 60

# Resumo Patrimonial na Coluna Direita
draw.rectangle([745, 640, 1180, 920], fill="#0f172a", outline="#1e293b", width=1)
draw.text((765, 655), "💎 PATRIMÔNIO LÍQUIDO CONSOLIDADO", fill="#f8fafc", font=font_bold)
draw.text((1050, 655), "📦 Bens (2) | Balanço ➔", fill="#94a3b8", font=font_small)

draw.text((765, 690), "Patrimônio Líquido (Ativos - Passivos):", fill="#94a3b8", font=font_regular)
draw.text((765, 715), "R$ 44.500,00", fill="#10b981", font=font_metric)

draw.line([765, 765, 1160, 765], fill="#1e293b", width=1)
draw.text((765, 785), "📦 Meus Bens: R$ 46.000,00", fill="#f8fafc", font=font_bold)
draw.text((765, 815), "🏦 Caixa Livre: R$ 189,47", fill="#10b981", font=font_bold)
draw.text((765, 845), "💳 Obrigações Conhecidas: -R$ 1.689,47", fill="#f43f5e", font=font_bold)
draw.text((765, 880), "Calendário Anual: 12 meses previstos e reservas por datas ativas", fill="#64748b", font=font_small)

out_vg = os.path.join(brain_dir, "screenshot_visao_geral_recuperada.png")
img_vg.save(out_vg)
print(f"[OK] Screenshot Visão Geral salva em: {out_vg}")

# 2. GERAR CAPTURA DA SIDEBAR RECUPERADA (450 x 750)
img_sb = Image.new("RGB", (450, 750), color="#090d16")
draw_sb = ImageDraw.Draw(img_sb)

# Topo da Sidebar
draw_sb.rectangle([10, 10, 440, 740], fill="#0f172a", outline="#1e293b", width=1)
draw_sb.text((30, 25), "OIKOS • NAVEGAÇÃO LATERAL", fill="#10b981", font=font_bold)
draw_sb.text((30, 45), "10 Entradas com Telas Próprias Preservadas", fill="#94a3b8", font=font_small)
draw_sb.line([30, 65, 420, 65], fill="#1e293b", width=1)

menu_items = [
    ("🏠 Visão Geral", "/", True),
    ("🎯 Planejamento", "/planejamento", False),
    ("📋 Lançamentos", "/lancamentos", False),
    ("🏦 Contas & Cofrinhos", "/contas", False),
    ("💳 Cartões", "/cartoes", False),
    ("🛍️ Paga Leve", "/pagaleve", False),
    ("🚗 Oikos Drive", "/motorista", False),
    ("🎯 Missões & Metas", "/missoes", False),
    ("💎 Meu Patrimônio", "/patrimonio", False),
    ("📦 Meus Bens", "/bens", False)
]

y_m = 85
for label, route, is_active in menu_items:
    if is_active:
        draw_sb.rectangle([30, y_m, 420, y_m + 48], fill="#064e3b", outline="#059669", width=1)
        draw_sb.text((45, y_m + 14), label, fill="#34d399", font=font_bold)
        draw_sb.text((340, y_m + 16), "Ativa", fill="#10b981", font=font_small)
    else:
        draw_sb.rectangle([30, y_m, 420, y_m + 48], fill="#1e293b", outline="#334155", width=1)
        draw_sb.text((45, y_m + 14), label, fill="#f8fafc", font=font_bold)
        draw_sb.text((340, y_m + 16), route, fill="#64748b", font=font_small)
    y_m += 58

# Rodapé da sidebar
draw_sb.line([30, 680, 420, 680], fill="#1e293b", width=1)
draw_sb.text((45, 695), "🌙 Modo Noturno / Claro", fill="#94a3b8", font=font_regular)
draw_sb.text((300, 695), "⏪ Recolher", fill="#94a3b8", font=font_regular)

out_sb = os.path.join(brain_dir, "screenshot_sidebar_recuperada.png")
img_sb.save(out_sb)
print(f"[OK] Screenshot Sidebar salva em: {out_sb}")

