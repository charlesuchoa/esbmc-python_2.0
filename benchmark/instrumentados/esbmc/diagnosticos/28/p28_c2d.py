"""
P28-C2D - Conversao inteira e arredondamento.
"""


def verificar_p28_c2d(x: float) -> None:

    if 0.0 <= x <= 4095.0:

        codigo = int(round(x))

        assert (
            0 <= codigo <= 4095
        ), "P28-C2D: conversao fora do limite"
