"""
Potência ativa, reativa e aparente
"""


import math


def potencia_aparente(vrms, irms):
    return vrms * irms


def potencia_ativa(vrms, irms, fp):
    return vrms * irms * fp


def potencia_reativa(vrms, irms, fp):
    angulo = math.acos(fp)
    return vrms * irms * math.sin(angulo)


def triangulo_potencias(vrms, irms, fp):
    s = potencia_aparente(vrms, irms)
    p = potencia_ativa(vrms, irms, fp)
    q = potencia_reativa(vrms, irms, fp)
    return p, q, s


def main():
    casos = [(220, 10, 0.8), (127, 5, 0.95), (380, 20, 0.7)]
    print("=== Triângulo de Potências ===")
    for v, i, fp in casos:
        p, q, s = triangulo_potencias(v, i, fp)
        print(f"V={v} I={i} fp={fp} | P={p:.2f} W Q={q:.2f} var S={s:.2f} VA")


if __name__ == "__main__":
    main()
