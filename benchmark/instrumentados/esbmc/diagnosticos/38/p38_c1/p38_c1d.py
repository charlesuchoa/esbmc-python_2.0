def verificar_p38(soc: float, delta: float) -> None:
    if 0.0 <= soc <= 100.0 and 1.0 <= delta <= 50.0:
        soc_final = soc - delta
        assert soc_final <= soc
