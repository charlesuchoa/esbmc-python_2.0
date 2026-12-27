"""
P05-O - Verificacao simbolica da tensao inicial RC.

Escopo:
- Tempo fixado em zero.
- exp(0) = 1.
- Tensao de alimentacao simbolica.
- Propriedade condicionada ao intervalo de 1 a 24 V.

Nao verifica a dinamica RC para t > 0.
"""


def tensao_carga(vfonte: float) -> float:
    return vfonte * (1.0 - 1.0)


def verificar_p05(vfonte: float) -> None:

    assert (
        not (1.0 <= vfonte <= 24.0)
        or tensao_carga(vfonte) == 0.0
    ), "P05: tensao inicial de carga diferente de zero"
