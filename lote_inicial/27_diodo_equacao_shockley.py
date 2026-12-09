"""
Corrente de diodo pela equação de Shockley
"""


import math


def corrente_diodo(vd, isat, n, vt):
    return isat * (math.exp(vd / (n * vt)) - 1.0)


def resistencia_dinamica(corrente, n, vt):
    return n * vt / corrente


def main():
    isat = 1e-12
    n = 2.0
    vt = 0.02585
    tensoes = [0.1, 0.2, 0.4, 0.6, 0.7, 0.8]
    print("=== Diodo Shockley ===")
    for vd in tensoes:
        i = corrente_diodo(vd, isat, n, vt)
        rd = resistencia_dinamica(i, n, vt) if i > 0 else float("inf")
        print(f"Vd={vd:.3f} V | Id={i:.8e} A | rd={rd:.3f} ohm")


if __name__ == "__main__":
    main()
# Observação didática 34: ajuste os valores de entrada para novos estudos.
# Observação didática 35: ajuste os valores de entrada para novos estudos.
# Observação didática 36: ajuste os valores de entrada para novos estudos.
# Observação didática 37: ajuste os valores de entrada para novos estudos.
# Observação didática 38: ajuste os valores de entrada para novos estudos.
# Observação didática 39: ajuste os valores de entrada para novos estudos.
# Observação didática 40: ajuste os valores de entrada para novos estudos.
