import math
def potencia_reativa(v, i, fp):
    return v * i * math.sin(math.acos(fp))
v, i, fp = (220, 10, 0.8)
assert potencia_reativa(v, i, fp) > 0.0
