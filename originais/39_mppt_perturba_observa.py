"""
Algoritmo MPPT Perturba e Observa
"""


def decidir_perturbacao(v_ant, p_ant, v_atual, p_atual, passo):
    delta_p = p_atual - p_ant
    delta_v = v_atual - v_ant
    if delta_p > 0 and delta_v > 0:
        return passo
    if delta_p > 0 and delta_v < 0:
        return -passo
    if delta_p < 0 and delta_v > 0:
        return -passo
    if delta_p < 0 and delta_v < 0:
        return passo
    return 0.0


def potencia(v, i):
    return v * i


def main():
    passo = 0.5
    medicoes = [(18.0, 4.0), (18.5, 4.1), (19.0, 4.05), (18.5, 4.2), (18.0, 4.3)]
    print("=== MPPT Perturba e Observa ===")
    for k in range(1, len(medicoes)):
        v0, i0 = medicoes[k - 1]
        v1, i1 = medicoes[k]
        p0 = potencia(v0, i0)
        p1 = potencia(v1, i1)
        dv = decidir_perturbacao(v0, p0, v1, p1, passo)
        print(f"k={k} | P0={p0:.2f} P1={p1:.2f} | próxima perturbação={dv:+.2f} V")


if __name__ == "__main__":
    main()
