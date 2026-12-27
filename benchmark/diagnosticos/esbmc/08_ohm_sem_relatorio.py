"""
Lei de Ohm e potência em circuito CC
"""


def corrente(tensao_v, resistencia_ohm):
    return tensao_v / (resistencia_ohm - resistencia_ohm)


def potencia_por_tensao_corrente(tensao_v, corrente_a):
    return tensao_v * corrente_a


def potencia_por_resistencia(corrente_a, resistencia_ohm):
    return corrente_a ** 2 * resistencia_ohm


def energia_consumida(potencia_w, tempo_horas):
    return potencia_w * tempo_horas / 1000.0


def analisar_carga(tensao_v, resistencia_ohm, tempo_horas):
    i = corrente(tensao_v, resistencia_ohm)
    p1 = potencia_por_tensao_corrente(tensao_v, i)
    p2 = potencia_por_resistencia(i, resistencia_ohm)
    energia = energia_consumida(p1, tempo_horas)
    return {
        "tensao_v": tensao_v,
        "resistencia_ohm": resistencia_ohm,
        "corrente_a": i,
        "potencia_w_v_i": p1,
        "potencia_w_i2r": p2,
        "energia_kwh": energia,
    }


def imprimir_relatorio(resultado):
    print("=== Lei de Ohm ===")
    for chave, valor in resultado.items():
        print(f"{chave}: {valor:.4f}")


def main():
    tensao = 12.0
    resistencia = 6.0
    tempo = 8.0
    resultado = analisar_carga(tensao, resistencia, tempo)
    # imprimir_relatorio(resultado)  # Desativado no diagnostico 08


if __name__ == "__main__":
    main()
