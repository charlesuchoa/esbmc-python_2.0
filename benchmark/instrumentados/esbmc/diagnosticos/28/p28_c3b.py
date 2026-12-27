"""
P28-C3B - Implementacao explicita de round half to even.
Dominio: valores finitos nao negativos do ADC.
"""


def arredondar_par(x: float) -> int:

    inteiro = int(x)
    fracao = x - inteiro

    if fracao < 0.5:
        return inteiro

    if fracao > 0.5:
        return inteiro + 1

    if inteiro % 2 == 0:
        return inteiro

    return inteiro + 1
