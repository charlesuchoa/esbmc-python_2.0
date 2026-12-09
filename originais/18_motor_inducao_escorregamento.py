"""
Escorregamento em motor de indução
"""


def velocidade_sincrona(frequencia, polos):
    return 120.0 * frequencia / polos


def escorregamento(ns, nr):
    return (ns - nr) / ns


def frequencia_rotor(frequencia_estator, s):
    return frequencia_estator * s


def main():
    frequencia = 60.0
    polos = 4
    ns = velocidade_sincrona(frequencia, polos)
    velocidades = [1790, 1750, 1700, 1600]
    print("=== Motor de Indução ===")
    print(f"Ns={ns:.2f} rpm")
    for nr in velocidades:
        s = escorregamento(ns, nr)
        fr = frequencia_rotor(frequencia, s)
        print(f"Nr={nr} rpm | s={s:.5f} | fr={fr:.4f} Hz")


if __name__ == "__main__":
    main()
# Observação didática 36: ajuste os valores de entrada para novos estudos.
# Observação didática 37: ajuste os valores de entrada para novos estudos.
# Observação didática 38: ajuste os valores de entrada para novos estudos.
# Observação didática 39: ajuste os valores de entrada para novos estudos.
# Observação didática 40: ajuste os valores de entrada para novos estudos.
