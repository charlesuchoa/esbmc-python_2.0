import math

def ganho(freq: float, fc: float) -> float:
    return 1.0 / math.sqrt(1.0 + (freq / fc) ** 2)

def verificar(a: float) -> None:
    if 0.0 <= a <= 100000.0:
        assert 0.0 < ganho(a, 1000.0) <= 1.0
