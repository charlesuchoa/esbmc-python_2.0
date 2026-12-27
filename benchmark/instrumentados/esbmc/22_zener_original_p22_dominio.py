"""
P22 - Regulador de tensao com diodo Zener.
Versao original instrumentada.

Propriedade:
    0 < iz < ir

Dominio simbolico:
    200.0 <= rl <= 1000.0

Parametros fixos:
    vin = 15.0 V
    vz = 5.1 V
    rs = 330.0 ohms

Regime:
    Regulacao no modelo idealizado.
"""


def corrente_resistor(
    vin: float, vz: float, rs: float
) -> float:
    return (vin - vz) / rs


def corrente_carga(
    vz: float, rl: float
) -> float:
    return vz / rl


def corrente_zener(
    ir: float, il: float
) -> float:
    return ir - il


def verificar_p22(rl: float) -> None:

    if 200.0 <= rl <= 1000.0:

        ir = corrente_resistor(15.0, 5.1, 330.0)

        il = corrente_carga(5.1, rl)

        iz = corrente_zener(ir, il)

        assert (
            0.0 < iz < ir
        ), "P22: corrente Zener fora do limite fisico"
