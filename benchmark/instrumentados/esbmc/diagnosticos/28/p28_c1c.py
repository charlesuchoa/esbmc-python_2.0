"""
P28-C1C - Exponenciacao e divisao em ponto flutuante.
"""


def passo_quantizacao(
    vref: float, bits: int
) -> float:

    return vref / (2 ** bits - 1)


def verificar_p28_c1c() -> None:

    q = passo_quantizacao(3.3, 12)

    assert (
        0.000805 < q < 0.000806
    ), "P28-C1C: passo de quantizacao incorreto"
