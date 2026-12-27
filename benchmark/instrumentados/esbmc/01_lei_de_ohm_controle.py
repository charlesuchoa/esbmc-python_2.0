"""
Controle instrumentado do Programa 01.

Implementacao original da Lei de Ohm.
Pre-condicao: resistencia positiva.
Propriedade P01: denominador diferente de zero.
"""


def corrente(tensao_v: float, resistencia_ohm: float) -> float:
    __ESBMC_assume(resistencia_ohm > 0.0)

    denominador = resistencia_ohm

    assert denominador != 0.0, "P01: divisao por zero"

    return tensao_v / denominador
