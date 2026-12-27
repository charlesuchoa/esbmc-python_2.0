"""
P31-C2D - Acumulacao de duas amostras simbolicas.

Divisor mantido em 4 para comparacao diagnostica.
"""


def verificar_p31_c2d(
    x1: float,
    x2: float
) -> None:

    if (
        -20.0 <= x1 <= 20.0
        and -20.0 <= x2 <= 20.0
    ):

        soma = 0.0

        soma += x1 * x1
        soma += x2 * x2

        radicando = soma / 4

        assert (
            radicando >= 0.0
        ), "P31-C2D: radicando negativo"
