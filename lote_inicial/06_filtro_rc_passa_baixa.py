"""
Filtro RC passa-baixa
"""


import math


def frequencia_corte(r, c):
    return 1.0 / (2.0 * math.pi * r * c)


def ganho(freq, fc):
    return 1.0 / math.sqrt(1.0 + (freq / fc) ** 2)


def ganho_db(g):
    return 20.0 * math.log10(g)


def fase_graus(freq, fc):
    return -math.degrees(math.atan(freq / fc))


def resposta_frequencia():
    r = 1000.0
    c = 100e-9
    fc = frequencia_corte(r, c)
    frequencias = [10, 100, 500, 1000, 2000, 5000, 10000, 50000]
    print("=== Filtro RC Passa-Baixa ===")
    print(f"fc = {fc:.2f} Hz")
    print("f(Hz) | ganho | ganho(dB) | fase(graus)")
    for f in frequencias:
        g = ganho(f, fc)
        print(f"{f:6.0f} | {g:6.4f} | {ganho_db(g):9.3f} | {fase_graus(f, fc):11.3f}")


if __name__ == "__main__":
    resposta_frequencia()
