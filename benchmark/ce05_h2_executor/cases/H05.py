import math

def thd(fundamental, harmonicos):
    soma = 0.0
    for h in harmonicos:
        soma += h ** 2
    return math.sqrt(soma) / fundamental

def verificar(a: float):
    if 1.0 <= a <= 440.0:
        assert thd(a, [0.0, 0.0]) == 0.0
