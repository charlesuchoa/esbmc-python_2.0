"""
P28-C1B - Exponenciacao inteira parametrizada.
"""


def niveis_adc(bits: int) -> int:

    return 2 ** bits - 1


def verificar_p28_c1b() -> None:

    niveis = niveis_adc(12)

    assert niveis == 4095, "P28-C1B: exponenciacao incorreta"
