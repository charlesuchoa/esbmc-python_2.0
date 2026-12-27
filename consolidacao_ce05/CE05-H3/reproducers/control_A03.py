def verificar(a: float):
    if 0.0 <= a <= 1000.0:
        assert abs(a) <= 1000.0
