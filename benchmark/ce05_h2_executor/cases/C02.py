import math
import cmath
def fasor(magnitude, graus):
    return magnitude * cmath.exp(1j * math.radians(graus))
a = fasor(127.0, 0.0)
b = fasor(127.0, -120.0)
for nome, valor in [("Vab", a - b)]:
    print(nome, math.degrees(cmath.phase(valor)))
