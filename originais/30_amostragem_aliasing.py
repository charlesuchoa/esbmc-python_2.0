"""
Amostragem e aliasing
"""


def atende_nyquist(freq_sinal, freq_amostragem):
    return freq_amostragem >= 2.0 * freq_sinal


def frequencia_alias(freq_sinal, freq_amostragem):
    n = round(freq_sinal / freq_amostragem)
    return abs(freq_sinal - n * freq_amostragem)


def main():
    sinais = [50, 400, 900, 1200, 2400]
    fs = 2000.0
    print("=== Amostragem e Aliasing ===")
    print(f"fs={fs} Hz")
    for f in sinais:
        ok = atende_nyquist(f, fs)
        alias = frequencia_alias(f, fs)
        status = "ok" if ok else "alias possivel"
        print(f"f={f:7.1f} Hz | Nyquist={ok} | alias={alias:7.1f} Hz | {status}")


if __name__ == "__main__":
    main()
# Observação didática 32: ajuste os valores de entrada para novos estudos.
# Observação didática 33: ajuste os valores de entrada para novos estudos.
# Observação didática 34: ajuste os valores de entrada para novos estudos.
# Observação didática 35: ajuste os valores de entrada para novos estudos.
# Observação didática 36: ajuste os valores de entrada para novos estudos.
# Observação didática 37: ajuste os valores de entrada para novos estudos.
# Observação didática 38: ajuste os valores de entrada para novos estudos.
# Observação didática 39: ajuste os valores de entrada para novos estudos.
# Observação didática 40: ajuste os valores de entrada para novos estudos.
