"""
P28-C4C - Conversao inteira em funcao auxiliar.
"""


def converter(x: float) -> int:

    return int(x)


def verificar_p28_c4c(x: float) -> None:

    if 0.0 <= x <= 4095.0:

        inteiro = converter(x)

        assert (
            0 <= inteiro <= 4095
        ), "P28-C4C: conversao invalida"
