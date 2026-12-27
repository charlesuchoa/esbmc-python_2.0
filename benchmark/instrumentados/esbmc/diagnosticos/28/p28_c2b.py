"""
P28-C2B - Arredondamento concreto.
"""


def verificar_p28_c2b() -> None:

    assert round(1.4) == 1
    assert round(1.6) == 2

    assert round(0.5) == 0
    assert round(1.5) == 2
    assert round(2.5) == 2
    assert round(3.5) == 4

    assert round(-0.5) == 0
    assert round(-1.5) == -2
    assert round(-2.5) == -2

    assert round(4095.0) == 4095
