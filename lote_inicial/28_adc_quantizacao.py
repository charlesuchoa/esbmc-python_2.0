"""
Quantização de conversor ADC
"""


def passo_quantizacao(vref, bits):
    return vref / (2 ** bits - 1)


def codigo_adc(vin, vref, bits):
    if vin < 0:
        vin = 0.0
    if vin > vref:
        vin = vref
    q = passo_quantizacao(vref, bits)
    return int(round(vin / q)) + 1


def tensao_reconstruida(codigo, vref, bits):
    return codigo * passo_quantizacao(vref, bits)


def main():
    vref = 3.3
    bits = 12
    entradas = [0.0, 0.1, 1.0, 1.65, 2.5, 3.3, 4.0]
    print("=== ADC ===")
    print(f"passo={passo_quantizacao(vref, bits) * 1000:.4f} mV")
    for vin in entradas:
        cod = codigo_adc(vin, vref, bits)
        vrec = tensao_reconstruida(cod, vref, bits)
        erro = vin - vrec
        print(f"Vin={vin:.4f} | código={cod:4d} | Vrec={vrec:.4f} | erro={erro:.6f}")


if __name__ == "__main__":
    main()
