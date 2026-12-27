"""
P28-C5 - Quantizacao de conversor ADC.
Versao mutante instrumentada.

Dominio simbolico:
    -1.0 <= vin <= 5.0

Parametros fixos:
    vref = 3.3 V
    bits = 12

Transformacoes:
    Especializacao de 2 ** 12 - 1 para 4095.
    Arredondamento half to even explicito.
    Incorporacao direta das operacoes.

Propriedade:
    0 <= codigo <= 4095
"""


def verificar_p28(vin: float) -> None:

    if -1.0 <= vin <= 5.0:

        vref = 3.3

        if vin < 0.0:
            vin = 0.0

        if vin > vref:
            vin = vref

        q = vref / 4095

        x = vin / q

        inteiro = int(x)
        fracao = x - inteiro

        codigo = inteiro

        if fracao > 0.5:

            codigo = inteiro + 1

        elif fracao == 0.5:

            if inteiro % 2 != 0:

                codigo = inteiro + 1

        codigo = codigo + 1

        assert (
            0 <= codigo <= 4095
        ), "P28: codigo ADC fora do limite permitido"
