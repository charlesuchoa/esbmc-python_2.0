"""
Estimativa de valor RMS
"""


import math


def rms(amostras):
    soma = 0.0
    for x in amostras:
        soma += x * x
    return math.sqrt(soma / len(amostras))


def valor_medio(amostras):
    return sum(amostras) / len(amostras)


def fator_crista(amostras):
    pico = max(abs(x) for x in amostras)
    return pico / rms(amostras)


def main():
    amostras = [0, 10, 14.14, 10, 0, -10, -14.14, -10]
    print("=== Estimador RMS ===")
    print(f"Média={valor_medio(amostras):.4f}")
    print(f"RMS={rms(amostras):.4f}")
    print(f"Fator de crista={fator_crista(amostras):.4f}")
    for i, x in enumerate(amostras):
        print(f"amostra[{i}]={x:.4f}")


if __name__ == "__main__":
    main()
# Observação didática 40: ajuste os valores de entrada para novos estudos.
