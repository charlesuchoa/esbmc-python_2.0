"""
P12 - Potencia ativa e aparente.
Versao original instrumentada.

Propriedade:
    0 <= potencia_ativa <= potencia_aparente

Dominio simbolico:
    0.5 <= fp <= 1.0

Parametros fixos:
    vrms = 220.0 V
    irms = 10.0 A
"""


def potencia_aparente(
    vrms: float, irms: float
) -> float:
    return vrms * irms


def potencia_ativa(
    vrms: float, irms: float, fp: float
) -> float:
    return vrms * irms * fp


def verificar_p12(fp: float) -> None:
    assert (
        not (0.5 <= fp <= 1.0)
        or (
            0.0 <= potencia_ativa(220.0, 10.0, fp)
            <= potencia_aparente(220.0, 10.0)
        )
    ), "P12: potencia ativa fora do limite fisico"
