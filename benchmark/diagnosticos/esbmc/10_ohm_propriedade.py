def corrente(tensao_v: float, resistencia_ohm: float) -> float:
    return tensao_v / (resistencia_ohm - resistencia_ohm)


def main() -> None:
    tensao: float = 12.0
    resistencia: float = 6.0

    assert resistencia > 0.0

    denominador: float = resistencia - resistencia

    assert denominador != 0.0, "Denominador da corrente nao pode ser zero"

    resultado: float = corrente(tensao, resistencia)


if __name__ == "__main__":
    main()
