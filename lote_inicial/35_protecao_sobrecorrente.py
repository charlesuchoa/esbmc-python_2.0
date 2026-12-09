"""
Relé de sobrecorrente temporizado
"""


def tempo_iec_normal_inverso(corrente, pickup, tms):
    m = corrente / pickup
    return tms * 0.14 / (m ** 0.02 - 1.0)


def atua(corrente, pickup):
    return corrente >= pickup


def main():
    pickup = 100.0
    tms = 0.2
    correntes = [80, 100, 120, 200, 500, 1000]
    print("=== Relé de Sobrecorrente ===")
    for i in correntes:
        if atua(i, pickup):
            tempo = tempo_iec_normal_inverso(i, pickup, tms)
            print(f"I={i:6.1f} A | atua=True | tempo={tempo:.4f} s")
        else:
            print(f"I={i:6.1f} A | atua=False | tempo=infinito")


if __name__ == "__main__":
    main()
# Observação didática 33: ajuste os valores de entrada para novos estudos.
# Observação didática 34: ajuste os valores de entrada para novos estudos.
# Observação didática 35: ajuste os valores de entrada para novos estudos.
# Observação didática 36: ajuste os valores de entrada para novos estudos.
# Observação didática 37: ajuste os valores de entrada para novos estudos.
# Observação didática 38: ajuste os valores de entrada para novos estudos.
# Observação didática 39: ajuste os valores de entrada para novos estudos.
# Observação didática 40: ajuste os valores de entrada para novos estudos.
