"""
P31-C2B - Preservacao dos limites pela adicao.
"""


def verificar_p31_c2b(
    acumulador: float,
    parcela: float
) -> None:

    if (
        0.0 <= acumulador <= 1200.0
        and 0.0 <= parcela <= 400.0
    ):

        soma = acumulador + parcela

        assert (
            0.0 <= soma <= 1600.0
        ), "P31-C2B: soma fora dos limites"
