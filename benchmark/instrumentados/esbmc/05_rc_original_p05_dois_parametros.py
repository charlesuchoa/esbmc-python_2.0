"""
P05-F - Diagnostico de chamada entre funcoes.

Objetivo:
Investigar o processamento de uma chamada
com dois parametros float.

Esta variante nao representa a dinamica
completa do circuito RC.
"""


def tensao_carga(
    vfonte: float,
    fator: float
) -> float:
    return vfonte * (1.0 - fator)


def verificar_p05() -> None:
    vfonte = 12.0
    fator = 1.0

    vc = tensao_carga(vfonte, fator)

    assert vc == 0.0, (
        "P05: tensao inicial de carga diferente de zero"
    )
