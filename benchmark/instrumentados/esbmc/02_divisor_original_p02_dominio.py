"""
P02 - Controle original com dominio simbolico limitado.

Dominio:
1 <= vin <= 24
1000 <= r2 <= 10000
2*r2 <= r1 <= 100000

Propriedade:
Vout < Vin/2
"""


def divisor_sem_carga(vin: float, r1: float, r2: float) -> float:
    return vin * r2 / (r1 + r2)


def verificar_p02(vin: float, r1: float, r2: float) -> None:
    if (
        vin >= 1.0
        and vin <= 24.0
        and r2 >= 1000.0
        and r2 <= 10000.0
        and r1 >= 2.0 * r2
        and r1 <= 100000.0
    ):
        saida = divisor_sem_carga(vin, r1, r2)

        assert saida < vin / 2.0, "P02: tensao de saida invalida"
