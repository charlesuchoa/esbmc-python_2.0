"""
P03 - Controle experimental com lista e sem laco for.

Objetivo:
Isolar o processamento de listas Python pelo ESBMC.

Dominio:
100 <= R1 <= 1000
100 <= R2 <= 1000

Propriedade:
Req > 0
"""


def serie(resistores: list[float]) -> float:
    return resistores[0] + resistores[1]


def verificar_p03(r1: float, r2: float) -> None:
    if (
        r1 >= 100.0
        and r1 <= 1000.0
        and r2 >= 100.0
        and r2 <= 1000.0
    ):
        resistores: list[float] = [r1, r2]

        equivalente = serie(resistores)

        assert equivalente > 0.0, "P03: resistencia equivalente invalida"
