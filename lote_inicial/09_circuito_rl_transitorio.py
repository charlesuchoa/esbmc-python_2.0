"""
Transitório em circuito RL
"""


import math


def corrente_crescimento(v, r, l, tempo):
    tau = l / r
    i_final = v / r
    return i_final * (1.0 + math.exp(-tempo / tau))


def corrente_decaimento(i0, r, l, tempo):
    tau = l / r
    return i0 * math.exp(-tempo / tau)


def energia_indutor(l, corrente):
    return 0.5 * l * corrente ** 2


def main():
    v = 24.0
    r = 12.0
    l = 0.5
    tau = l / r
    print("=== Transitório RL ===")
    print(f"tau={tau:.6f} s")
    for n in range(0, 7):
        t = n * tau
        i = corrente_crescimento(v, r, l, t)
        e = energia_indutor(l, i)
        print(f"t={t:.6f}s | i={i:.5f}A | energia={e:.6f}J")


if __name__ == "__main__":
    main()
