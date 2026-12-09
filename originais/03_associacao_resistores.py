"""
Associação série e paralela de resistores
"""


def serie(resistores):
    total = 0.0
    for r in resistores:
        total += r
    return total


def paralelo(resistores):
    soma_inversos = 0.0
    for r in resistores:
        soma_inversos += 1.0 / r
    return 1.0 / soma_inversos


def corrente_total(tensao, resistencia_equivalente):
    return tensao / resistencia_equivalente


def queda_tensao_serie(corrente, resistores):
    quedas = []
    for r in resistores:
        quedas.append(corrente * r)
    return quedas


def estudar():
    resistores = [100.0, 220.0, 330.0, 470.0]
    tensao = 24.0
    req_serie = serie(resistores)
    req_paralelo = paralelo(resistores)
    i_serie = corrente_total(tensao, req_serie)
    i_paralelo = corrente_total(tensao, req_paralelo)
    print("=== Associação de Resistores ===")
    print("Resistores:", resistores)
    print(f"Req série: {req_serie:.2f} ohm")
    print(f"Req paralelo: {req_paralelo:.2f} ohm")
    print(f"Corrente série: {i_serie:.4f} A")
    print(f"Corrente paralelo: {i_paralelo:.4f} A")
    print("Quedas série:", [round(v, 3) for v in queda_tensao_serie(i_serie, resistores)])


if __name__ == "__main__":
    estudar()
