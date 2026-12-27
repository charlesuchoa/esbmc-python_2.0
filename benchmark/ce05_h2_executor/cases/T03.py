def times(x, y):
    return x * y
def verificar(a: float):
    if 1.0 <= a <= 10.0:
        assert times(0.5, a) > 0.0
