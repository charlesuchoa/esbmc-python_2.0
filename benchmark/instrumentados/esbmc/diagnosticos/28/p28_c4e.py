"""
P28-C4E - Arredondamento com retorno unico.
"""


def arredondar_par(x: float) -> int:

    inteiro = int(x)
    fracao = x - inteiro

    codigo = inteiro

    if fracao > 0.5:

        codigo = inteiro + 1

    elif fracao == 0.5:

        if inteiro % 2 != 0:

            codigo = inteiro + 1

    return codigo


def verificar_p28_c4e(x: float) -> None:

    if 0.0 <= x <= 4095.0:

        codigo = arredondar_par(x)

        assert (
            0 <= codigo <= 4095
        ), "P28-C4E: codigo fora do limite"
