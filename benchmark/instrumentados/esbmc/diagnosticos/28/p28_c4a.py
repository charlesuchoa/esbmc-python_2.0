"""
P28-C4A - Subtracao entre float e int.
"""


def verificar_p28_c4a(x: float) -> None:

    if 0.0 <= x <= 4095.0:

        inteiro = int(x)
        fracao = x - inteiro

        assert (
            0.0 <= fracao < 1.0
        ), "P28-C4A: parte fracionaria invalida"
