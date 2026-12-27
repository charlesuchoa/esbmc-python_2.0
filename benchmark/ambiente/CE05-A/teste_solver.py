def verificar():
    tensao: float = 12.0
    resistencia: float = 6.0
    corrente: float = tensao / resistencia

    assert corrente == 2.0

verificar()
