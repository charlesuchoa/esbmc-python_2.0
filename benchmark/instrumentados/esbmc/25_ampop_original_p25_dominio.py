"""
P25 - Amplificador operacional inversor.
Versao original instrumentada.

Propriedade:
    ganho < 0

Dominio simbolico:
    1000.0 <= rf <= 100000.0

Parametro fixo:
    rin = 10000.0 ohms

Modelo:
    Ganho ideal do amplificador inversor.
"""


def ganho_inversor(rf: float, rin: float) -> float:
    return -rf / rin


def verificar_p25(rf: float) -> None:

    if 1000.0 <= rf <= 100000.0:

        ganho = ganho_inversor(rf, 10000.0)

        assert (
            ganho < 0.0
        ), "P25: ganho inversor nao negativo"
