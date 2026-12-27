"""
P31-C3C - Terceira etapa da acumulacao RMS.

Precondicao:
    acumulador entre 0 e 800
    parcela entre 0 e 400

Poscondicao:
    soma entre 0 e 1200
"""


def verificar_p31_c3c(
    acumulador: float,
    parcela: float
) -> None:

    if (
        0.0 <= acumulador <= 800.0
        and 0.0 <= parcela <= 400.0
    ):

        soma = acumulador

        soma += parcela

        assert (
            0.0 <= soma <= 1200.0
        ), "P31-C3C: terceira acumulacao invalida"
