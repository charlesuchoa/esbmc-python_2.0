def frequencia_alias(freq_sinal: float, freq_amostragem: float) -> float:
    n = round(freq_sinal / freq_amostragem)
    return abs(freq_sinal - n * freq_amostragem)

def verificar(a: float) -> None:
    if 0.0 <= a <= 100000.0:
        assert 0.0 <= frequencia_alias(a, 1000.0) <= 500.000000001
