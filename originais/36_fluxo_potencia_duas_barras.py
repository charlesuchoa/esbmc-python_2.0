"""
Fluxo de potência simplificado em duas barras
"""


import math


def potencia_ativa(v1, v2, x, delta_graus):
    delta = math.radians(delta_graus)
    return v1 * v2 / x * math.sin(delta)


def potencia_reativa(v1, v2, x, delta_graus):
    delta = math.radians(delta_graus)
    return (v1 * v1 - v1 * v2 * math.cos(delta)) / x


def main():
    v1 = 1.02
    v2 = 1.00
    x = 0.25
    angulos = [-20, -10, 0, 10, 20, 30]
    print("=== Fluxo de Potência Duas Barras ===")
    for d in angulos:
        p = potencia_ativa(v1, v2, x, d)
        q = potencia_reativa(v1, v2, x, d)
        print(f"delta={d:6.1f} graus | P={p:.4f} pu | Q={q:.4f} pu")


if __name__ == "__main__":
    main()
# Observação didática 36: ajuste os valores de entrada para novos estudos.
# Observação didática 37: ajuste os valores de entrada para novos estudos.
# Observação didática 38: ajuste os valores de entrada para novos estudos.
# Observação didática 39: ajuste os valores de entrada para novos estudos.
# Observação didática 40: ajuste os valores de entrada para novos estudos.
