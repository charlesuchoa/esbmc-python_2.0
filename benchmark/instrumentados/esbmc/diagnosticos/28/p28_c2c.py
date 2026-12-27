"""
P28-C2C - Arredondamento simbolico.
"""


def verificar_p28_c2c(x: float) -> None:

    if 0.0 <= x <= 4095.0:

        codigo = round(x)

        assert (
            0 <= codigo <= 4095
        ), "P28-C2C: arredondamento fora do limite"
