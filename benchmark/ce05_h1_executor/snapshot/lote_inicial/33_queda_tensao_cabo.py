"""
Queda de tensão em cabo
"""


def resistencia_cabo(resistividade, comprimento, area_mm2):
    area_m2 = area_mm2 * 1e-6
    return resistividade * comprimento / area_m2


def queda_tensao_monofasica(corrente, resistencia_total):
    return corrente * resistencia_total


def percentual_queda(queda, tensao):
    return queda / tensao * 100.0


def main():
    rho_cobre = 1.72e-8
    comprimento = 30.0
    areas = [1.5, 2.5, 4.0, 6.0, 10.0]
    corrente = 20.0
    tensao = 220.0
    print("=== Queda de Tensão em Cabo ===")
    for area in areas:
        r_ida_volta = 2 * resistencia_cabo(rho_cobre, comprimento, area)
        queda = queda_tensao_monofasica(corrente, r_ida_volta)
        perc = percentual_queda(queda, tensao)
        print(f"área={area:4.1f} mm2 | R={r_ida_volta:.4f} ohm | queda={queda:.3f} V | {perc:.2f}%")


if __name__ == "__main__":
    main()
# Observação didática 38: ajuste os valores de entrada para novos estudos.
# Observação didática 39: ajuste os valores de entrada para novos estudos.
# Observação didática 40: ajuste os valores de entrada para novos estudos.
