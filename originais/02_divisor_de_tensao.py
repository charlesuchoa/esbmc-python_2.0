"""
Divisor de tensão resistivo com carga
"""


def divisor_sem_carga(vin, r1, r2):
    return vin * r2 / (r1 + r2)


def paralelo(a, b):
    return (a * b) / (a + b)


def divisor_com_carga(vin, r1, r2, carga):
    r_equivalente = paralelo(r2, carga)
    return vin * r_equivalente / (r1 + r_equivalente)


def erro_percentual(valor_ideal, valor_real):
    return abs(valor_ideal - valor_real) / valor_ideal * 100.0


def estudar_divisor():
    vin = 10.0
    r1 = 10000.0
    r2 = 5000.0
    cargas = [100000.0, 47000.0, 10000.0, 5000.0, 1000.0]
    ideal = divisor_sem_carga(vin, r1, r2)
    print("=== Divisor de Tensão ===")
    print(f"Vout ideal sem carga: {ideal:.4f} V")
    for carga in cargas:
        real = divisor_com_carga(vin, r1, r2, carga)
        erro = erro_percentual(ideal, real)
        print(f"Carga={carga:8.1f} ohm | Vout={real:.4f} V | erro={erro:.2f}%")


def main():
    estudar_divisor()


if __name__ == "__main__":
    main()
