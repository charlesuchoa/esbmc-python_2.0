"""
Ponte de Wheatstone
"""


def tensao_meio(vin, r_superior, r_inferior):
    return vin * r_inferior / (r_superior + r_inferior)


def saida_ponte(vin, r1, r2, r3, r4):
    va = tensao_meio(vin, r1, r2)
    vb = tensao_meio(vin, r3, r4)
    return va - vb


def esta_balanceada(r1, r2, r3, r4, tolerancia=1e-6):
    razao_1 = r1 / r2
    razao_2 = r3 / r4
    return abs(razao_1 - razao_2) < tolerancia


def estimar_sensor(vin, r_ref, r_sensor):
    return saida_ponte(vin, r_ref, r_ref, r_ref, r_sensor)


def main():
    vin = 5.0
    r1 = 1000.0
    r2 = 1000.0
    r3 = 1000.0
    sensores = [900.0, 950.0, 1000.0, 1050.0, 1100.0]
    print("=== Ponte de Wheatstone ===")
    for r4 in sensores:
        vout = saida_ponte(vin, r1, r2, r3, r4)
        bal = esta_balanceada(r1, r2, r3, r4)
        print(f"R_sensor={r4:.1f} ohm | Vout={vout:.6f} V | balanceada={bal}")


if __name__ == "__main__":
    main()
