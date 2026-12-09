"""
Amplificador operacional não inversor
"""


def ganho_nao_inversor(rf, rg):
    return 1.0 + rf / rg


def saida(vin, rf, rg):
    return ganho_nao_inversor(rf, rg) * vin


def main():
    rf = 90000.0
    rg = 10000.0
    vcc = 15.0
    sinais = [0.05, 0.1, 0.5, 1.0, 2.0]
    print("=== AmpOp Não Inversor ===")
    ganho = ganho_nao_inversor(rf, rg)
    print(f"Ganho={ganho:.2f}")
    for vin in sinais:
        vout = saida(vin, rf, rg)
        if vout > vcc:
            vout = vcc
        print(f"Vin={vin:.3f} V | Vout={vout:.3f} V")


if __name__ == "__main__":
    main()
# Observação didática 34: ajuste os valores de entrada para novos estudos.
# Observação didática 35: ajuste os valores de entrada para novos estudos.
# Observação didática 36: ajuste os valores de entrada para novos estudos.
# Observação didática 37: ajuste os valores de entrada para novos estudos.
# Observação didática 38: ajuste os valores de entrada para novos estudos.
# Observação didática 39: ajuste os valores de entrada para novos estudos.
# Observação didática 40: ajuste os valores de entrada para novos estudos.
