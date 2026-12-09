"""
Correção de fator de potência com banco capacitivo
"""


import math


def kvar_capacitor(p_kw, fp_atual, fp_desejado):
    phi1 = math.acos(fp_atual)
    phi2 = math.acos(fp_desejado)
    return p_kw * (math.tan(phi1) - math.tan(phi2))


def capacitancia_por_fase(q_var, tensao, frequencia):
    omega = 2.0 * math.pi * frequencia
    return q_var / (omega * tensao ** 2)


def main():
    p_kw = 75.0
    fp_atual = 0.72
    fp_desejado = 0.95
    tensao = 220.0
    frequencia = 60.0
    kvar = kvar_capacitor(p_kw, fp_atual, fp_desejado)
    c = capacitancia_por_fase(kvar * 1000.0, tensao, frequencia)
    print("=== Correção de Fator de Potência ===")
    print(f"P={p_kw:.2f} kW")
    print(f"kVAr necessário={kvar:.3f}")
    print(f"Capacitância aproximada por fase={c * 1e6:.3f} uF")
    print("Use valores comerciais e proteções adequadas no projeto real.")


if __name__ == "__main__":
    main()
# Observação didática 40: ajuste os valores de entrada para novos estudos.
