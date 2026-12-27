"""
P28-C2A - Divisao com denominador constante.
"""


def passo_quantizacao(vref: float) -> float:

    return vref / 4095


def verificar_p28_c2a() -> None:

    q = passo_quantizacao(3.3)

    assert (
        0.000805 < q < 0.000806
    ), "P28-C2A: passo de quantizacao incorreto"
