"""
MOSFET como chave
"""


def corrente_carga(vdd, rload):
    return vdd / rload


def perda_conducao(corrente, rds_on):
    return corrente ** 2 * rds_on


def energia_chaveamento(v, i, ton, toff, freq):
    return 0.5 * v * i * (ton + toff) * freq


def main():
    vdd = 24.0
    rload = 12.0
    rds = 0.05
    ton = 50e-9
    toff = 80e-9
    freq = 20000.0
    i = corrente_carga(vdd, rload)
    pcond = perda_conducao(i, rds)
    psw = energia_chaveamento(vdd, i, ton, toff, freq)
    print("=== MOSFET Chaveamento ===")
    print(f"I carga={i:.3f} A")
    print(f"Perda condução={pcond:.4f} W")
    print(f"Perda chaveamento aproximada={psw:.4f} W")
    print(f"Perda total={pcond + psw:.4f} W")


if __name__ == "__main__":
    main()
# Observação didática 40: ajuste os valores de entrada para novos estudos.
