# -*- coding: utf-8 -*-
"""
Atualiza templates/contas.html para exibir a badge de finalidade do cofrinho.
"""

def main():
    with open('templates/contas.html', 'r', encoding='utf-8') as f:
        code = f.read()

    target = '''                <h3 class="font-bold text-white text-sm group-hover:text-amber-300 transition leading-tight">
                  {{ cof.nome }}
                </h3>
                <p class="text-[10px] text-slate-400 line-clamp-1">{{ cof.objetivo or 'Reserva dedicada' }}</p>
              </div>
            </div>
          </div>'''

    novo = '''                <h3 class="font-bold text-white text-sm group-hover:text-amber-300 transition leading-tight">
                  {{ cof.nome }}
                </h3>
                <p class="text-[10px] text-slate-400 line-clamp-1">{{ cof.objetivo or 'Reserva dedicada' }}</p>
              </div>
            </div>
          </div>

          <!-- Finalidade do Cofrinho -->
          <div class="mt-2 flex items-center justify-between">
            <span class="text-[9px] px-2 py-0.5 rounded-full font-semibold border {% if cof.finalidade == 'envelope' %}bg-blue-500/10 text-blue-400 border-blue-500/20{% elif cof.finalidade == 'reserva_seguranca' %}bg-emerald-500/10 text-emerald-400 border-emerald-500/20{% elif cof.finalidade == 'objetivo' %}bg-amber-500/10 text-amber-400 border-amber-500/20{% else %}bg-slate-800 text-slate-400 border-slate-700{% endif %}">
              {% if cof.finalidade == 'envelope' %}✉️ Envelope
              {% elif cof.finalidade == 'reserva_seguranca' %}🛡️ Reserva de Segurança
              {% elif cof.finalidade == 'objetivo' %}🎯 Objetivo
              {% else %}📦 Outro / Não Definida{% endif %}
            </span>
            <a href="/objetivos#secao-finalidades-cofrinhos" title="Alterar finalidade em Objetivos" class="text-[10px] text-slate-400 hover:text-amber-400 transition">
              Alterar ➔
            </a>
          </div>'''

    assert target in code, "Target em contas.html não encontrado"
    code = code.replace(target, novo, 1)

    with open('templates/contas.html', 'w', encoding='utf-8') as f:
        f.write(code)

    print("templates/contas.html atualizado com sucesso!")

if __name__ == '__main__':
    main()

