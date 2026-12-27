def corrente(tensao: float, resistencia: float) -> float:
    return tensao / (resistencia - resistencia)


def main() -> None:
    tensao: float = 12.0
    resistencia: float = 6.0
    resultado: float = corrente(tensao, resistencia)


if __name__ == "__main__":
    main()
