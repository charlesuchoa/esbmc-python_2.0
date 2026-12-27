"""
Programa 01 — Mutante instrumentado.
Propriedade P01: denominador diferente de zero.
Dominio: resistencia_ohm > 0.0.
"""


def corrente(tensao_v: float, resistencia_ohm: float) -> float:
    denominador = resistencia_ohm - resistencia_ohm

    if resistencia_ohm > 0.0:
        assert denominador != 0.0, "P01: divisao por zero"

    return tensao_v / denominador
