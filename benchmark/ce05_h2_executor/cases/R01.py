import math
def verificar(a: float):
    if 0.8 <= a <= 1.2:
        assert a / 0.1 * math.sin(math.radians(0.0)) == 0.0
