"""
P31-C2A - Limites do quadrado de uma amostra.
"""


def verificar_p31_c2a(x: float) -> None:

    if -20.0 <= x <= 20.0:

        quadrado = x * x

        assert (
            0.0 <= quadrado <= 400.0
        ), "P31-C2A: quadrado fora dos limites"
