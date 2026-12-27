def corrente(tensao: float, resistencia: float) -> float:
    return tensao / resistencia


def main() -> None:
    tensao: float = 12.0
    resistencia: float = 0.0

    resultado: float = corrente(tensao, resistencia)
    assert resultado >= 0.0


if __name__ == "__main__":
    main()
