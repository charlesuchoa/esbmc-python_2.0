"""
Filtro RL passa-baixa
"""


import math


def frequencia_corte_rl(r, l):
    return r / (2.0 * math.pi * l)


def ganho_indutor_saida(freq, fc):
    x = freq / fc
    return x / math.sqrt(1.0 + x * x)


def ganho_resistor_saida(freq, fc):
    x = freq / fc
    return 1.0 / math.sqrt(1.0 + x * x)


def estudar():
    r = 100.0
    l = 50e-3
    fc = frequencia_corte_rl(r, l)
    print("=== Filtro RL ===")
    print(f"R={r} ohm L={l} H fc={fc:.2f} Hz")
    for f in [10, 50, 100, 200, 500, 1000, 5000]:
        gr = ganho_resistor_saida(f, fc)
        gl = ganho_indutor_saida(f, fc)
        print(f"f={f:6.1f} Hz | V_R/Vin={gr:.4f} | V_L/Vin={gl:.4f}")


def main():
    estudar()


if __name__ == "__main__":
    main()
