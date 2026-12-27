import math
def potencia_reativa(vrms, irms, fp):
    return vrms * irms * math.sin(math.acos(fp))
for v, i, fp in [(220, 10, 0.8), (127, 5, 0.95)]:
    assert potencia_reativa(v, i, fp) > 0.0
