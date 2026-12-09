"""
Amplificador operacional inversor
"""


def ganho_inversor(rf, rin):
    return -rf / rin


def saida(vin, rf, rin):
    return ganho_inversor(rf, rin) * vin


def saturar(vout, vcc_pos, vcc_neg):
    if vout > vcc_pos:
        return vcc_pos
    if vout < vcc_neg:
        return vcc_neg
    return vout


def main():
    rin = 10000.0
    rf = 47000.0
    alimentacao = 12.0
    entradas = [-2.0, -1.0, -0.1, 0.1, 1.0, 2.0]
    print("=== AmpOp Inversor ===")
    print(f"Ganho={ganho_inversor(rf, rin):.3f}")
    for vin in entradas:
        vout = saida(vin, rf, rin)
        vlim = saturar(vout, alimentacao, -alimentacao)
        print(f"Vin={vin:6.2f} V | Vout ideal={vout:8.3f} V | saturado={vlim:8.3f} V")


if __name__ == "__main__":
    main()
# Observação didática 40: ajuste os valores de entrada para novos estudos.
