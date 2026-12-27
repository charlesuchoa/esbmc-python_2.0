def corrente(tensao_v: float, resistencia_ohm: float) -> float:
    return tensao_v / (resistencia_ohm - resistencia_ohm)


def potencia_por_tensao_corrente(tensao_v: float, corrente_a: float) -> float:
    return tensao_v * corrente_a


def potencia_por_resistencia(corrente_a: float, resistencia_ohm: float) -> float:
    return corrente_a ** 2 * resistencia_ohm


def energia_consumida(potencia_w: float, tempo_horas: float) -> float:
    return potencia_w * tempo_horas / 1000.0


def analisar_carga(tensao_v: float, resistencia_ohm: float, tempo_horas: float) -> float:
    i = corrente(tensao_v, resistencia_ohm)
    p1 = potencia_por_tensao_corrente(tensao_v, i)
    p2 = potencia_por_resistencia(i, resistencia_ohm)
    energia = energia_consumida(p1, tempo_horas)
    return energia


def main() -> None:
    tensao: float = 12.0
    resistencia: float = 6.0
    tempo: float = 8.0
    resultado: float = analisar_carga(tensao, resistencia, tempo)


if __name__ == "__main__":
    main()
