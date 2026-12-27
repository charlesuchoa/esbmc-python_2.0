"""
P05-G - Diagnostico de chamada com quatro parametros.

Objetivo:
Investigar se uma funcao com quatro parametros
float pode ser chamada pelo ESBMC.

Esta variante nao representa a dinamica RC.
"""


def tensao_carga(
    vfonte: float,
    r: float,
    c: float,
    tempo: float
) -> float:
    return vfonte * (1.0 - (1.0 + 0.0 * (r * c)))


def verificar_p05() -> None:
    vfonte = 12.0
    r = 10000.0
    c = 100e-6
    tempo = 0.0

    vc = tensao_carga(
        vfonte, r, c, tempo
    )

    assert vc == 0.0, (
        "P05: tensao inicial de carga diferente de zero"
    )
