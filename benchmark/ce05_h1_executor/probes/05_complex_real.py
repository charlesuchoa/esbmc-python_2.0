def z_resistor(a: float) -> complex:
    return complex(a, 0.0)

def verificar(a: float) -> None:
    if 1.0 <= a <= 1000.0:
        assert z_resistor(a).real == a
