"""
Potência de painel solar fotovoltaico
"""


def potencia_painel(irradiancia, area, eficiencia):
    return irradiancia * area * eficiencia


def ajustar_temperatura(potencia_stc, temp_celula, coef=-0.004):
    return potencia_stc * (1.0 + coef * (temp_celula - 25.0))


def energia_diaria(potencia_w, horas_sol):
    return potencia_w * horas_sol / 1000.0


def main():
    area = 1.8
    eficiencia = 0.20
    horas = 5.0
    cenarios = [(1000, 25), (800, 35), (600, 45), (400, 50)]
    print("=== Painel Solar ===")
    for irr, temp in cenarios:
        pstc = potencia_painel(irr, area, eficiencia)
        preal = ajustar_temperatura(pstc, temp)
        energia = energia_diaria(preal, horas)
        print(f"G={irr} W/m2 T={temp}C | P={preal:.2f} W | E={energia:.3f} kWh/dia")


if __name__ == "__main__":
    main()
# Observação didática 36: ajuste os valores de entrada para novos estudos.
# Observação didática 37: ajuste os valores de entrada para novos estudos.
# Observação didática 38: ajuste os valores de entrada para novos estudos.
# Observação didática 39: ajuste os valores de entrada para novos estudos.
# Observação didática 40: ajuste os valores de entrada para novos estudos.
