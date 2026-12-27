"""
P02 - Divisor de tensao: controle original.
Propriedade: Vout < Vin/2 quando Vin > 0 e R1 > R2 > 0.
"""


def divisor_sem_carga(vin: float, r1: float, r2: float) -> float:
    return vin * r2 / (r1 + r2)


def verificar_p02() -> None:
    vin = 10.0
    r1 = 10000.0
    r2 = 5000.0

    saida = divisor_sem_carga(vin, r1, r2)

    assert saida < vin / 2.0, "P02: tensao de saida invalida"
