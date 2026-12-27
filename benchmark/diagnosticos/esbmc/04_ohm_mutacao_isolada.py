def corrente(tensao_v: float, resistencia_ohm: float) -> float:
    return tensao_v / (resistencia_ohm - resistencia_ohm)


def main() -> None:
    tensao: float = 12.0
    resistencia: float = 6.0

    resultado: float = corrente(tensao, resistencia)


if __name__ == "__main__":
    main()
