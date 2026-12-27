"""
P28-C4D - Arredondamento diretamente na verificacao.
Sem funcao auxiliar.
"""


def verificar_p28_c4d(x: float) -> None:

    if 0.0 <= x <= 4095.0:

        inteiro = int(x)
        fracao = x - inteiro

        codigo = inteiro

        if fracao > 0.5:

            codigo = inteiro + 1

        elif fracao == 0.5:

            if inteiro % 2 != 0:

                codigo = inteiro + 1

        assert (
            0 <= codigo <= 4095
        ), "P28-C4D: codigo fora do limite"
