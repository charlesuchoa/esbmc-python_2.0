"""
DAC por PWM e valor médio
"""


def valor_medio_pwm(vcc, duty):
    return vcc * duty


def duty_para_tensao(vout, vcc):
    return vout / vcc


def ripple_rc(vcc, duty, frequencia_pwm, r, c):
    tau = r * c
    fator = 1.0 / (frequencia_pwm * tau)
    return vcc * duty * (1.0 - duty) * fator


def main():
    vcc = 5.0
    freq = 20000.0
    r = 1000.0
    c = 10e-6
    print("=== DAC por PWM ===")
    for duty in [0.1, 0.25, 0.5, 0.75, 0.9]:
        vmed = valor_medio_pwm(vcc, duty)
        ripple = ripple_rc(vcc, duty, freq, r, c)
        print(f"duty={duty:.2f} | Vmed={vmed:.3f} V | ripple estimado={ripple:.6f} V")


if __name__ == "__main__":
    main()
# Observação didática 37: ajuste os valores de entrada para novos estudos.
# Observação didática 38: ajuste os valores de entrada para novos estudos.
# Observação didática 39: ajuste os valores de entrada para novos estudos.
# Observação didática 40: ajuste os valores de entrada para novos estudos.
