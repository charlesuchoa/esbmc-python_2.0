def corrente(tensao: int, resistencia: int) -> int:
    return tensao // (resistencia - resistencia)


def main() -> None:
    tensao: int = 12
    resistencia: int = 6
    resultado: int = corrente(tensao, resistencia)


if __name__ == "__main__":
    main()
