def verificar_corrente(tensao_v: float, resistencia_ohm: float) -> None:
    if resistencia_ohm > 0.0:
        denominador: float = resistencia_ohm - resistencia_ohm

        assert denominador != 0.0, \
            "Denominador deve ser diferente de zero"

        corrente: float = tensao_v / denominador


def main() -> None:
    verificar_corrente(12.0, 6.0)


if __name__ == "__main__":
    main()
