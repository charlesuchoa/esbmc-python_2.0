def verificar(a: float):
    if 0.0 <= a <= 100000.0:
        assert abs(a - round(a / 1000.0) * 1000.0) <= 500.000000001
