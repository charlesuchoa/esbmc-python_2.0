"""
P05 - Circuito RC: tensao inicial de carga.

Objetivo:
Verificar que um capacitor inicialmente
descarregado apresenta tensao nula em t=0.

Parametros:
Vfonte = 12.0 V
R = 10000.0 ohms
C = 100e-6 F
Tempo = 0.0 s

Propriedade:
Vc(0) == 0.0
"""

import math


def tensao_carga(
    vfonte: float,
    r: float,
    c: float,
    tempo: float
) -> float:
    tau = r * c
    return vfonte * (1.0 - math.exp(-tempo / tau))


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
