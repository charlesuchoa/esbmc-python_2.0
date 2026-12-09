"""
Sistema trifásico equilibrado
"""


import math
import cmath


def fasor(magnitude, graus):
    return magnitude * cmath.exp(1j * math.radians(graus))


def tensoes_fase(vfase):
    return {
        "Va": fasor(vfase, 0.0),
        "Vb": fasor(vfase, -120.0),
        "Vc": fasor(vfase, 120.0),
    }


def tensao_linha(va, vb):
    return va - vb


def main():
    vfase = 127.0
    fases = tensoes_fase(vfase)
    vab = tensao_linha(fases["Va"], fases["Vb"])
    vbc = tensao_linha(fases["Vb"], fases["Vc"])
    vca = tensao_linha(fases["Vc"], fases["Va"])
    print("=== Sistema Trifásico Equilibrado ===")
    for nome, valor in fases.items():
        print(nome, abs(valor), math.degrees(cmath.phase(valor)))
    for nome, valor in [("Vab", vab), ("Vbc", vbc), ("Vca", vca)]:
        print(nome, f"{abs(valor):.3f} V", f"{math.degrees(cmath.phase(valor)):.3f} graus")


if __name__ == "__main__":
    main()
