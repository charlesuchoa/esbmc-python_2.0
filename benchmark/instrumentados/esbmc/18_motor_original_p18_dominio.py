"""
P18 - Escorregamento em motor de inducao.
Versao original instrumentada.

Propriedade:
    0 < escorregamento < 1

Dominio simbolico:
    1500 <= nr <= 1799

Parametro fixo:
    ns = 1800.0 rpm

Regime:
    Motor subsincrono
"""


def escorregamento(
    ns: float, nr: int
) -> float:
    return (ns - nr) / ns


def verificar_p18(nr: int) -> None:
    assert (
        not (1500 <= nr <= 1799)
        or (
            0.0 < escorregamento(1800.0, nr)
            < 1.0
        )
    ), "P18: escorregamento fora do limite fisico"
