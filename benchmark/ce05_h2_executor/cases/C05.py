import math
import cmath
def fasor(magnitude, graus):
    return magnitude * cmath.exp(1j * math.radians(graus))
fases = {"Va": fasor(127.0, 0.0), "Vb": fasor(127.0, -120.0)}
a = fases["Va"] - fases["Vb"]
for nome, valor in [("Vab", a)]:
    print(nome, f"{math.degrees(cmath.phase(valor)):.3f} graus")
