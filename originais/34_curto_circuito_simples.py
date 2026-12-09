"""
Corrente de curto-circuito simplificada
"""


def corrente_curto(tensao_fase, impedancia_equivalente):
    return tensao_fase / impedancia_equivalente


def potencia_curto(tensao_linha, corrente):
    raiz3 = 1.7320508075688772
    return raiz3 * tensao_linha * corrente


def main():
    tensao_linha = 380.0
    tensao_fase = tensao_linha / 1.7320508075688772
    impedancias = [0.5, 0.2, 0.1, 0.05, 0.02]
    print("=== Curto-Circuito Simplificado ===")
    for z in impedancias:
        i = corrente_curto(tensao_fase, z)
        scc = potencia_curto(tensao_linha, i)
        print(f"Zeq={z:.3f} ohm | Icc={i:.2f} A | Scc={scc/1000:.2f} kVA")


if __name__ == "__main__":
    main()
# Observação didática 31: ajuste os valores de entrada para novos estudos.
# Observação didática 32: ajuste os valores de entrada para novos estudos.
# Observação didática 33: ajuste os valores de entrada para novos estudos.
# Observação didática 34: ajuste os valores de entrada para novos estudos.
# Observação didática 35: ajuste os valores de entrada para novos estudos.
# Observação didática 36: ajuste os valores de entrada para novos estudos.
# Observação didática 37: ajuste os valores de entrada para novos estudos.
# Observação didática 38: ajuste os valores de entrada para novos estudos.
# Observação didática 39: ajuste os valores de entrada para novos estudos.
# Observação didática 40: ajuste os valores de entrada para novos estudos.
