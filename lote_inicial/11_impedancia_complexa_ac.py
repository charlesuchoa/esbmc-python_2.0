"""
Impedância complexa em corrente alternada
"""


import cmath
import math


def z_resistor(r):
    return complex(r, 0.0)


def z_indutor(freq, l):
    return complex(0.0, 2.0 * math.pi * freq * l)


def z_capacitor(freq, c):
    return complex(0.0, -1.0 / (2.0 * math.pi * freq * c))


def serie(componentes):
    total = complex(0.0, 0.0)
    for z in componentes:
        total += z
    return total


def polar(z):
    return abs(z), math.degrees(cmath.phase(z))


def main():
    freq = 60.0
    r = z_resistor(50.0)
    l = z_indutor(freq, 0.1)
    c = z_capacitor(freq, 100e-6)
    z_total = serie([r, l, c])
    modulo, angulo = polar(z_total)
    print("=== Impedância AC ===")
    print(f"Z_total={z_total}")
    print(f"|Z|={modulo:.4f} ohm")
    print(f"fase={angulo:.4f} graus")


if __name__ == "__main__":
    main()
