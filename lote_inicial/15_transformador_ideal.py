"""
Transformador ideal
"""


def tensao_secundaria(vp, np, ns):
    return vp * np / ns


def corrente_secundaria(ip, np, ns):
    return ip * np / ns


def potencia(v, i):
    return v * i


def main():
    vp = 220.0
    ip = 2.0
    np = 1000
    ns = 200
    vs = tensao_secundaria(vp, np, ns)
    isec = corrente_secundaria(ip, np, ns)
    pp = potencia(vp, ip)
    ps = potencia(vs, isec)
    print("=== Transformador Ideal ===")
    print(f"Vp={vp} V Ip={ip} A")
    print(f"Np={np} Ns={ns}")
    print(f"Vs={vs:.3f} V Is={isec:.3f} A")
    print(f"Pprim={pp:.3f} W Psec={ps:.3f} W")
    print(f"erro ideal={abs(pp - ps):.8f} W")


if __name__ == "__main__":
    main()
# Observação didática 40: ajuste os valores de entrada para novos estudos.
