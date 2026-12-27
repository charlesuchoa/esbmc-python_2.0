"""
P28-C3A - Conversao inteira simbolica.
"""


def verificar_p28_c3a(x: float) -> None:

    if 0.0 <= x <= 4095.0:

        inteiro = int(x)

        assert (
            0 <= inteiro <= 4095
        ), "P28-C3A: conversao inteira fora do limite"
