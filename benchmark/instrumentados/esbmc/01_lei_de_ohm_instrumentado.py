"""
Experimento instrumentado ESBMC — Programa 01.

Propriedade P01:
O denominador da divisao deve ser diferente de zero.

Origem:
lote_inicial/01_lei_de_ohm_circuito_cc.py

Este arquivo e uma derivacao experimental minima.
Nao substitui o programa original nem o mutante.
"""


def corrente(tensao_v: float, resistencia_ohm: float) -> float:
    denominador = resistencia_ohm - resistencia_ohm

    assert denominador != 0.0, "P01: divisao por zero"

    return tensao_v / denominador
