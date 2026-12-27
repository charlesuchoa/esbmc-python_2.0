"""
P04 - Ponte de Wheatstone balanceada.

Objetivo:
Verificar que a tensao de saida de uma ponte
balanceada e igual a zero.

Dominio:
100 <= R <= 10000
Vin = 5.0 V

Propriedade:
Vout == 0.0
"""


def tensao_meio(
    vin: float,
    r_superior: float,
    r_inferior: float
) -> float:
    return vin * r_inferior / (r_superior + r_inferior)


def saida_ponte(
    vin: float,
    r1: float,
    r2: float,
    r3: float,
    r4: float
) -> float:
    va = tensao_meio(vin, r1, r2)
    vb = tensao_meio(vin, r3, r4)
    return va - vb


def verificar_p04(r: float) -> None:
    if r >= 100.0 and r <= 10000.0:
        vin = 5.0

        vout = saida_ponte(
            vin, r, r, r, r
        )

        assert vout == 0.0, (
            "P04: ponte balanceada com tensao nao nula"
        )
