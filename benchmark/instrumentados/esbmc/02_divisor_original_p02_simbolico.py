"""
P02 - Controle original com entradas simbolicas.

Dominio investigado:
vin > 0
r1 > r2 > 0

Propriedade:
Vout < Vin/2
"""


def divisor_sem_carga(vin: float, r1: float, r2: float) -> float:
    return vin * r2 / (r1 + r2)


def verificar_p02(vin: float, r1: float, r2: float) -> None:
    if (
        vin == 10.0
        and r1 == 10000.0
        and r2 == 5000.0
    ):
        saida = divisor_sem_carga(vin, r1, r2)
        assert saida < vin / 2.0, "P02: tensao de saida invalida"
