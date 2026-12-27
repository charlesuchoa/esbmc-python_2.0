"""
Carga e descarga de capacitor em circuito RC
"""


import math


def tensao_carga(vfonte, r, c, tempo):
    tau = r * c
    return vfonte * (1.0 - math.exp(-tempo / tau))


def tensao_descarga(vinicial, r, c, tempo):
    tau = r * c
    return vinicial * math.exp(-tempo / tau)


def constante_tempo(r, c):
    return r * c


def tabela_rc():
    vfonte = 12.0
    r = 10000.0
    c = 100e-6
    tau = constante_tempo(r, c)
    tempos = [0, tau, 2 * tau, 3 * tau, 4 * tau, 5 * tau]
    print("=== Circuito RC ===")
    print(f"Constante de tempo: {tau:.4f} s")
    print("Tempo(s) | Carga(V) | Descarga(V)")
    for t in tempos:
        vc = tensao_carga(vfonte, r, c, t)
        vd = tensao_descarga(vfonte, r, c, t)
        print(f"{t:8.4f} | {vc:8.4f} | {vd:10.4f}")


def main():
    tabela_rc()


if __name__ == "__main__":
    main()
