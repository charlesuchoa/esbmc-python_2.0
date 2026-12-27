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

def verificar(a: float):
    if 1000.0 <= a <= 100000.0:
        assert 0.0 <= ponto_operacao(12.0, a, 100.0, 100.0)[2] <= 12.0
