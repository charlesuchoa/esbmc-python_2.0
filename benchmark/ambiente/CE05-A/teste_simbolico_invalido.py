def verificar(tensao: float, resistencia: float) -> None:
    if 1.0 <= tensao <= 24.0:
        if 1.0 <= resistencia <= 100.0:
            corrente: float = tensao / resistencia
            assert corrente <= 1.0
