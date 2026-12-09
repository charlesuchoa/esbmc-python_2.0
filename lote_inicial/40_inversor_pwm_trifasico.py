"""
Sinais senoidais para PWM trifásico
"""


import math


def referencia_senoidal(indice, frequencia, tempo, fase_graus):
    angulo = 2.0 * math.pi * frequencia * tempo + math.radians(fase_graus)
    return indice * math.sin(angulo)


def gerar_referencias(indice, frequencia, passo, quantidade):
    dados = []
    for n in range(quantidade):
        t = n * passo
        va = referencia_senoidal(indice, frequencia, t, 0)
        vb = referencia_senoidal(indice, frequencia, t, -120)
        vc = referencia_senoidal(indice, frequencia, t, 120)
        dados.append((t, va, vb, vc))
    return dados


def main():
    indice = 0.8
    frequencia = 60.0
    passo = 1.0 / 1000.0
    quantidade = 20
    print("=== Referências SPWM Trifásicas ===")
    print("t | Va_ref | Vb_ref | Vc_ref")
    for t, va, vb, vc in gerar_referencias(indice, frequencia, passo, quantidade):
        print(f"{t:.5f} | {va:+.4f} | {vb:+.4f} | {vc:+.4f}")


if __name__ == "__main__":
    main()
