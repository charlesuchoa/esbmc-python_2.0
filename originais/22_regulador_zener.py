"""
Regulador de tensão com diodo Zener
"""


def corrente_resistor(vin, vz, rs):
    return (vin - vz) / rs


def corrente_carga(vz, rl):
    return vz / rl


def corrente_zener(ir, il):
    return ir - il


def potencia_zener(vz, iz):
    return vz * iz


def main():
    vin = 15.0
    vz = 5.1
    rs = 330.0
    cargas = [1000.0, 470.0, 220.0, 100.0]
    print("=== Regulador Zener ===")
    for rl in cargas:
        ir = corrente_resistor(vin, vz, rs)
        il = corrente_carga(vz, rl)
        iz = corrente_zener(ir, il)
        pz = potencia_zener(vz, iz)
        estado = "regulando" if iz > 0 else "sem regulacao"
        print(f"RL={rl:7.1f} | Ir={ir:.4f} | Il={il:.4f} | Iz={iz:.4f} | Pz={pz:.4f} | {estado}")


if __name__ == "__main__":
    main()
