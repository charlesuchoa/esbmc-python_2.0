"""
Modelo simples de motor CC
"""


def corrente_armadura(v, e, ra):
    return (v - e) / ra


def fem_contra_eletromotriz(ke, omega):
    return ke * omega


def torque(kt, corrente):
    return kt * corrente


def simular_motor(v, ra, ke, kt, velocidades):
    resultados = []
    for omega in velocidades:
        e = fem_contra_eletromotriz(ke, omega)
        ia = corrente_armadura(v, e, ra)
        t = torque(kt, ia)
        resultados.append((omega, e, ia, t))
    return resultados


def main():
    velocidades = [0, 50, 100, 150, 200, 250]
    dados = simular_motor(24.0, 1.2, 0.08, 0.08, velocidades)
    print("=== Motor CC ===")
    print("omega | E | Ia | Torque")
    for omega, e, ia, t in dados:
        print(f"{omega:5.1f} | {e:6.2f} | {ia:7.3f} | {t:7.3f}")


if __name__ == "__main__":
    main()
