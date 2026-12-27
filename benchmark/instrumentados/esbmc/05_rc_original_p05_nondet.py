"""
P05-N - Verificacao simbolica da tensao inicial RC.

Escopo:
- Tempo fixado em zero.
- exp(0) = 1.
- Tensao de alimentacao simbolica.
- Sem restricao de intervalo.

Nao verifica a dinamica RC para t > 0.
"""


def tensao_carga(vfonte: float) -> float:
    return vfonte * (1.0 - 1.0)


def verificar_p05(vfonte: float) -> None:

    assert tensao_carga(vfonte) == 0.0, (
        "P05: tensao inicial de carga diferente de zero"
    )
