"""
Retificador de meia onda
"""


import math


def valor_medio_meia_onda(vm):
    return vm / math.pi


def valor_rms_meia_onda(vm):
    return vm / 2.0


def pico_from_rms(vrms):
    return vrms * math.sqrt(2.0)


def main():
    vrms_entrada = 127.0
    queda_diodo = 0.7
    vm = pico_from_rms(vrms_entrada) - queda_diodo
    vmedio = valor_medio_meia_onda(vm)
    vrms = valor_rms_meia_onda(vm)
    carga = 100.0
    imedio = vmedio / carga
    print("=== Retificador Meia Onda ===")
    print(f"Vm={vm:.3f} V")
    print(f"Vmedio={vmedio:.3f} V")
    print(f"Vrms={vrms:.3f} V")
    print(f"Imedio={imedio:.5f} A")


if __name__ == "__main__":
    main()
