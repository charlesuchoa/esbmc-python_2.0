def resistencia_cabo(resistividade, comprimento, area_mm2):
    area_m2 = area_mm2 * 1e-6
    return resistividade * comprimento / area_m2

def verificar(a: float):
    if 1.0 <= a <= 1000.0:
        assert resistencia_cabo(1.72e-8, a, 2.0) <= resistencia_cabo(1.72e-8, a, 1.0)
