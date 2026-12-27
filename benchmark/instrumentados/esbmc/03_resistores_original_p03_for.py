"""
P03 - Controle experimental com laco for e sem lista.

Objetivo:
Investigar o processamento do laco for pelo ESBMC.

Dominio:
100 <= R1 <= 1000
100 <= R2 <= 1000

Propriedade:
Req > 0
"""


def serie(r1: float, r2: float) -> float:
    total = 0.0

    for i in range(2):
        if i == 0:
            total += r1
        else:
            total += r2

    return total


def verificar_p03(r1: float, r2: float) -> None:
    if (
        r1 >= 100.0
        and r1 <= 1000.0
        and r2 >= 100.0
        and r2 <= 1000.0
    ):
        equivalente = serie(r1, r2)

        assert equivalente > 0.0, "P03: resistencia equivalente invalida"
