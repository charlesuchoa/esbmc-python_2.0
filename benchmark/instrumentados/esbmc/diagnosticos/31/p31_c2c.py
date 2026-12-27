"""
P31-C2C - Preservacao dos limites pela divisao.
"""


def verificar_p31_c2c(soma: float) -> None:

    if 0.0 <= soma <= 1600.0:

        radicando = soma / 4

        assert (
            0.0 <= radicando <= 400.0
        ), "P31-C2C: radicando fora dos limites"
