"""
P09 - Circuito RL transitorio.
Versao original instrumentada.

Propriedade:
    Corrente inicial igual a zero.

Especializacao:
    t = 0
    exp(0) = 1

Dominio:
    1 <= v <= 48
    r = 12 ohms
    l = 0.5 H
"""


def corrente_crescimento(v: float, r: float) -> float:
    i_final = v / r
    return i_final * (1.0 - 1.0)


def verificar_p09(v: float) -> None:
    assert (
        not (1.0 <= v <= 48.0)
        or corrente_crescimento(v, 12.0) == 0.0
    ), "P09: corrente inicial diferente de zero"
