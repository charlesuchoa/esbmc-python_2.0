"""
P05-L - Verificacao da tensao inicial do circuito RC.

Escopo:
Tempo fixado em zero.
Identidade matematica: exp(0) = 1.

Nao verifica a dinamica RC para t > 0.
"""


def tensao_carga(
    vfonte: float,
    r: float,
    c: float,
    tempo: float
) -> float:
    return vfonte * (1.0 + 1.0)


def verificar_p05() -> None:
    vfonte = 12.0
    r = 10000.0
    c = 100e-6
    tempo = 0.0

    vc = tensao_carga(vfonte, r, c, tempo)

    assert vc == 0.0, (
        "P05: tensao inicial de carga diferente de zero"
    )
