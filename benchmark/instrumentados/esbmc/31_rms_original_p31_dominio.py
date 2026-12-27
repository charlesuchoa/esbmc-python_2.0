"""
P31 - Estimador RMS.
Versao original instrumentada.

Propriedade:
    O argumento da raiz quadrada deve ser nao negativo.

Dominio simbolico:
    -20.0 <= x1 <= 20.0
    -20.0 <= x2 <= 20.0
    -20.0 <= x3 <= 20.0
    -20.0 <= x4 <= 20.0

Quantidade fixa de amostras: 4.

Instrumentacao:
    Desenrolamento explicito da acumulacao.
    Verificacao da precondicao de math.sqrt.
"""


def verificar_p31(
    x1: float,
    x2: float,
    x3: float,
    x4: float
) -> None:

    if (
        -20.0 <= x1 <= 20.0
        and -20.0 <= x2 <= 20.0
        and -20.0 <= x3 <= 20.0
        and -20.0 <= x4 <= 20.0
    ):

        soma = 0.0

        soma += x1 * x1
        soma += x2 * x2
        soma += x3 * x3
        soma += x4 * x4

        radicando = soma / 4

        assert (
            radicando >= 0.0
        ), "P31: argumento negativo na raiz quadrada RMS"
