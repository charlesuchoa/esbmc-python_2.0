def resistance(r, length, area):
    return r * length / (area * 1e-6)
def verificar(a: float):
    if 1.0 <= a <= 1000.0:
        assert resistance(1.72e-8, a, 2.0) <= resistance(1.72e-8, a, 1.0)
