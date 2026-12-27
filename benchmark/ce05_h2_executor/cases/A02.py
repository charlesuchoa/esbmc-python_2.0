def verificar(a: float):
    if 0.0 <= a <= 1000.0:
        assert abs(a - round(a)) <= 0.5
