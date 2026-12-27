import math
import cmath
def fasor(magnitude, graus):
    return magnitude * cmath.exp(1j * math.radians(graus))
fases = {"Va": fasor(127.0, 0.0), "Vb": fasor(127.0, -120.0)}
for nome, valor in fases.items():
    print(nome, abs(valor), math.degrees(cmath.phase(valor)))
