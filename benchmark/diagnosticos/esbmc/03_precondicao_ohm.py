def corrente(tensao: float, resistencia: float) -> float:
    assert resistencia != 0.0, "Resistencia nao pode ser zero"
    return tensao / resistencia


def main() -> None:
    tensao: float = 12.0
    resistencia: float = 0.0
    resultado: float = corrente(tensao, resistencia)


if __name__ == "__main__":
    main()
