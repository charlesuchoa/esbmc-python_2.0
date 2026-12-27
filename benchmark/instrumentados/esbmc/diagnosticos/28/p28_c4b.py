"""
P28-C4B - Modulo com inteiro simbolico.
"""


def verificar_p28_c4b(n: int) -> None:

    if 0 <= n <= 4095:

        resto = n % 2

        assert (
            resto == 0 or resto == 1
        ), "P28-C4B: resto invalido"
