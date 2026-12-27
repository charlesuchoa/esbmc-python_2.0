"""
P35 - Protecao de sobrecorrente.
Modelo instrumentado original.

Propriedade de seguranca:
A autorizacao da temporizacao exige
corrente estritamente superior ao pickup.

Dominio:
    corrente: [0.0, 2000.0] A
    pickup:   [1.0, 500.0] A

A equacao de temporizacao nao integra
esta obrigacao de verificacao.
"""


def atua(corrente: float, pickup: float) -> bool:

    return corrente > pickup


def verificar_p35(
    corrente: float,
    pickup: float
) -> None:

    if (
        0.0 <= corrente <= 2000.0
        and 1.0 <= pickup <= 500.0
    ):
        if atua(corrente, pickup):
            assert (
                corrente > pickup
            ), "P35: atuacao na fronteira singular"
