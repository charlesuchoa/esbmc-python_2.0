def verificar_p38(soc: float, corrente: float) -> None:
    if 0.0 <= soc <= 100.0 and 1.0 <= corrente <= 30.0:
        assert soc >= 0.0 and corrente > 0.0
