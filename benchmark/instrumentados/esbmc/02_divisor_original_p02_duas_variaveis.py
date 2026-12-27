"""
P02 - Controle original com duas resistencias simbolicas.

Vin = 10 V (constante)
1000 <= R2 <= 10000
2*R2 <= R1 <= 100000

Propriedade: Vout < 5 V
"""


def divisor_sem_carga(vin: float, r1: float, r2: float) -> float:
    return vin * r2 / (r1 + r2)


def verificar_p02(r1: float, r2: float) -> None:
    vin = 10.0

    if (
        r2 >= 1000.0
        and r2 <= 10000.0
        and r1 >= 2.0 * r2
        and r1 <= 100000.0
    ):
        saida = divisor_sem_carga(vin, r1, r2)

        assert saida < 5.0, "P02: tensao de saida invalida"
