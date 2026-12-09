"""
Frequência de ressonância em circuito RLC
"""


import math


def frequencia_ressonancia(l, c):
    return 1.0 / (2.0 * math.pi * math.sqrt(l * c))


def fator_qualidade_serie(r, l, c):
    w0 = 1.0 / math.sqrt(l * c)
    return w0 * l / r


def largura_banda(f0, q):
    return f0 / q


def main():
    r = 10.0
    l = 100e-3
    c = 10e-6
    f0 = frequencia_ressonancia(l, c)
    q = fator_qualidade_serie(r, l, c)
    bw = largura_banda(f0, q)
    print("=== Circuito RLC Série ===")
    print(f"R={r} ohm L={l} H C={c} F")
    print(f"f0={f0:.2f} Hz")
    print(f"Q={q:.2f}")
    print(f"largura de banda={bw:.2f} Hz")
    for fator in [0.5, 0.75, 1.0, 1.25, 1.5]:
        print(f"frequencia teste={fator * f0:.2f} Hz")


if __name__ == "__main__":
    main()
