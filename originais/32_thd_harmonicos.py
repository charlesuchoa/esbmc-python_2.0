"""
Cálculo de THD por harmônicos
"""


import math


def thd(fundamental, harmonicos):
    soma = 0.0
    for h in harmonicos:
        soma += h ** 2
    return math.sqrt(soma) / fundamental


def classificar_thd(valor):
    percentual = valor * 100.0
    if percentual < 5:
        return "baixo"
    if percentual < 10:
        return "moderado"
    return "alto"


def main():
    fundamental = 100.0
    harmonicos = [3.0, 2.0, 1.5, 0.5, 0.2]
    valor = thd(fundamental, harmonicos)
    print("=== THD ===")
    print(f"Fundamental={fundamental:.2f}")
    print("Harmônicos:", harmonicos)
    print(f"THD={valor * 100:.3f}%")
    print("Classificação:", classificar_thd(valor))


if __name__ == "__main__":
    main()
