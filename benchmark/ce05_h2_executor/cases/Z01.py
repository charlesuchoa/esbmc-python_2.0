import math
def potencia_reativa(vrms, irms, fp):
    return vrms * irms * math.sin(math.acos(fp))
for v, i, fp in [(220, 10, 0.8), (127, 5, 0.95), (380, 20, 0.7)]:
    q = potencia_reativa(v, i, fp)
    print(f"{q:.2f}")
