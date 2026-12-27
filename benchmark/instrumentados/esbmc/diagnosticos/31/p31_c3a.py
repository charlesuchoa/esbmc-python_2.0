"""
P31-C3A - Primeira etapa da acumulacao RMS.

Precondicao:
    acumulador inicial = 0
    parcela entre 0 e 400

Poscondicao:
    soma entre 0 e 400
"""


def verificar_p31_c3a(parcela: float) -> None:

    if 0.0 <= parcela <= 400.0:

        soma = 0.0

        soma += parcela

        assert (
            0.0 <= soma <= 400.0
        ), "P31-C3A: primeira acumulacao invalida"
