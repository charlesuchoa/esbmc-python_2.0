"""
Estimativa de corrente de partida de motor
"""


def corrente_nominal(potencia_w, tensao, rendimento, fp):
    return potencia_w / (tensao * rendimento * fp)


def corrente_partida(i_nominal, fator_partida):
    return i_nominal * fator_partida


def queda_tensao_partida(i_partida, impedancia_rede):
    return i_partida * impedancia_rede


def main():
    potencia = 5500.0
    tensao = 220.0
    rendimento = 0.88
    fp = 0.82
    fator = 6.5
    impedancia = 0.08
    i_n = corrente_nominal(potencia, tensao, rendimento, fp)
    i_p = corrente_partida(i_n, fator)
    queda = queda_tensao_partida(i_p, impedancia)
    print("=== Corrente de Partida ===")
    print(f"I nominal={i_n:.2f} A")
    print(f"I partida={i_p:.2f} A")
    print(f"queda estimada={queda:.2f} V")
    print(f"queda percentual={queda / tensao * 100:.2f}%")


if __name__ == "__main__":
    main()
# Observação didática 40: ajuste os valores de entrada para novos estudos.
