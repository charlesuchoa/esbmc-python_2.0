"""
Filtro RC passa-alta
"""


import math


def frequencia_corte(r, c):
    return 1.0 / (2.0 * math.pi * r * c)


def ganho_passa_alta(freq, fc):
    x = freq / fc
    return x / math.sqrt(1.0 + x * x)


def ganho_db(g):
    if g <= 0:
        return -999.0
    return 20.0 * math.log10(g)


def fase_graus(freq, fc):
    return 90.0 - math.degrees(math.atan(freq / fc))


def main():
    r = 2200.0
    c = 47e-9
    fc = frequencia_corte(r, c)
    frequencias = [10, 100, 500, 1000, 2000, 5000, 10000, 50000]
    print("=== Filtro RC Passa-Alta ===")
    print(f"fc = {fc:.2f} Hz")
    for f in frequencias:
        g = ganho_passa_alta(f, fc)
        print(f"f={f:7.1f} Hz | ganho={g:.4f} | dB={ganho_db(g):.2f} | fase={fase_graus(f, fc):.2f}")


if __name__ == "__main__":
    main()
