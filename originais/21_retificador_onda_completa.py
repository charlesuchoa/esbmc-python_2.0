"""
Retificador de onda completa em ponte
"""


import math


def pico(vrms):
    return vrms * math.sqrt(2.0)


def vmedio_ponte(vm, queda_diodo):
    return 2.0 * (vm - 2.0 * queda_diodo) / math.pi


def ripple_capacitivo(corrente, frequencia_rede, capacitancia):
    frequencia_ripple = 2.0 * frequencia_rede
    return corrente / (frequencia_ripple * capacitancia)


def main():
    vrms = 18.0
    freq = 60.0
    carga = 100.0
    c = 2200e-6
    vm = pico(vrms)
    vdc = vmedio_ponte(vm, 0.7)
    corrente = vdc / carga
    ripple = ripple_capacitivo(corrente, freq, c)
    print("=== Retificador Onda Completa ===")
    print(f"Vdc médio={vdc:.3f} V")
    print(f"I carga={corrente:.4f} A")
    print(f"Ripple aproximado={ripple:.3f} Vpp")


if __name__ == "__main__":
    main()
