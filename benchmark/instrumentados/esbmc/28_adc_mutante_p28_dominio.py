"""
P28 - Quantizacao de conversor ADC.
Versao mutante instrumentada.

Propriedade:
    0 <= codigo <= 4095

Dominio simbolico:
    -1.0 <= vin <= 5.0

Parametros fixos:
    vref = 3.3 V
    bits = 12

Modelo:
    Conversor ADC ideal com limitacao da entrada.
"""


def passo_quantizacao(
    vref: float, bits: int
) -> float:
    return vref / (2 ** bits - 1)


def codigo_adc(
    vin: float, vref: float, bits: int
) -> int:

    if vin < 0:
        vin = 0.0

    if vin > vref:
        vin = vref

    q = passo_quantizacao(vref, bits)

    return int(round(vin / q)) + 1


def verificar_p28(vin: float) -> None:

    if -1.0 <= vin <= 5.0:

        codigo = codigo_adc(vin, 3.3, 12)

        assert (
            0 <= codigo <= 4095
        ), "P28: codigo ADC fora do limite permitido"
