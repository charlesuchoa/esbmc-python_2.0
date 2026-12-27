"""
P31-C3B - Segunda etapa da acumulacao RMS.

Precondicao:
    acumulador entre 0 e 400
    parcela entre 0 e 400

Poscondicao:
    soma entre 0 e 800
"""


def verificar_p31_c3b(
    acumulador: float,
    parcela: float
) -> None:

    if (
        0.0 <= acumulador <= 400.0
        and 0.0 <= parcela <= 400.0
    ):

        soma = acumulador

        soma += parcela

        assert (
            0.0 <= soma <= 800.0
        ), "P31-C3B: segunda acumulacao invalida"
