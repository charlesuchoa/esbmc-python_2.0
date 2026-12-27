"""
P03 - Controle aritmetico isolado.

Variante sem lista e sem laco for.
Nao representa a verificacao do programa completo.

Dominio:
100 <= R1 <= 1000
100 <= R2 <= 1000

Propriedade:
Req > 0
"""


def serie(r1: float, r2: float) -> float:
    return r1 + r2


def verificar_p03(r1: float, r2: float) -> None:
    if (
        r1 >= 100.0
        and r1 <= 1000.0
        and r2 >= 100.0
        and r2 <= 1000.0
    ):
        equivalente = serie(r1, r2)

        assert equivalente > 0.0, "P03: resistencia equivalente invalida"
