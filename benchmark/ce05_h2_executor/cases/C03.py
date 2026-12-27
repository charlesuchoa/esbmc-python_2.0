import cmath
a = complex(1.0, 0.0)
b = complex(0.0, 1.0)
for nome, valor in [("Vab", a - b)]:
    print(nome, cmath.phase(valor))
