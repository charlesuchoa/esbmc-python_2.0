"""
P15 - Transformador ideal.
Versao original instrumentada.

Propriedade:
    0 < tensao_secundaria < tensao_primaria

Dominio simbolico:
    110.0 <= vp <= 440.0

Parametros fixos:
    np = 1000 espiras
    ns = 200 espiras
"""


def tensao_secundaria(
    vp: float, np: int, ns: int
) -> float:
    return vp * ns / np


def verificar_p15(vp: float) -> None:
    assert (
        not (110.0 <= vp <= 440.0)
        or (
            0.0 < tensao_secundaria(vp, 1000, 200)
            < vp
        )
    ), "P15: tensao secundaria fora do limite fisico"
