"""
Polarização de transistor BJT
"""


def corrente_base(vcc, vbe, rb):
    return (vcc - vbe) / rb


def corrente_coletor(beta, ib):
    return beta * ib


def tensao_coletor(vcc, ic, rc):
    return vcc - ic * rc


def ponto_operacao(vcc, rb, rc, beta):
    ib = corrente_base(vcc, 0.7, rb)
    ic = corrente_coletor(beta, ib)
    vc = tensao_coletor(vcc, ic, rc)
    return ib, ic, vc


def main():
    vcc = 12.0
    rb = 100000.0
    rc = 1000.0
    betas = [50, 100, 150, 200]
    print("=== Polarização BJT ===")
    for beta in betas:
        ib, ic, vc = ponto_operacao(vcc, rb, rc, beta)
        regiao = "ativa" if 0.2 < vc < vcc else "saturacao/corte"
        print(f"beta={beta:3d} | Ib={ib*1e6:.2f}uA | Ic={ic*1e3:.2f}mA | Vc={vc:.3f}V | {regiao}")


if __name__ == "__main__":
    main()
