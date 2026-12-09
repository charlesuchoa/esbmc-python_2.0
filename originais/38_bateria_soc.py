"""
Estimativa de estado de carga de bateria
"""


def atualizar_soc(soc_inicial, corrente_a, capacidade_ah, tempo_h):
    delta = corrente_a * tempo_h / capacidade_ah * 100.0
    return soc_inicial - delta


def limitar_soc(soc):
    if soc < 0:
        return 0.0
    if soc > 100:
        return 100.0
    return soc


def simular_descarga():
    capacidade = 60.0
    soc = 100.0
    perfil = [(5, 1), (10, 2), (20, 0.5), (3, 4), (15, 1)]
    print("=== SOC de Bateria ===")
    for corrente, tempo in perfil:
        soc = atualizar_soc(soc, corrente, capacidade, tempo)
        soc = limitar_soc(soc)
        print(f"I={corrente:5.2f} A | t={tempo:4.2f} h | SOC={soc:6.2f}%")


def main():
    simular_descarga()


if __name__ == "__main__":
    main()
# Observação didática 39: ajuste os valores de entrada para novos estudos.
# Observação didática 40: ajuste os valores de entrada para novos estudos.
