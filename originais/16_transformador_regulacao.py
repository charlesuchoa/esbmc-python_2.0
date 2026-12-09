"""
Regulação de tensão de transformador
"""


def regulacao_percentual(v_vazio, v_carga):
    return (v_vazio - v_carga) / v_carga * 100.0


def classificar_regulacao(reg):
    if reg < 2:
        return "excelente"
    if reg < 5:
        return "boa"
    if reg < 10:
        return "regular"
    return "ruim"


def main():
    medicoes = [
        (231.0, 220.0),
        (230.0, 225.0),
        (240.0, 210.0),
        (127.0, 126.0),
    ]
    print("=== Regulação de Transformador ===")
    for vazio, carga in medicoes:
        reg = regulacao_percentual(vazio, carga)
        print(f"V0={vazio} Vc={carga} | reg={reg:.2f}% | {classificar_regulacao(reg)}")


if __name__ == "__main__":
    main()
# Observação didática 38: ajuste os valores de entrada para novos estudos.
# Observação didática 39: ajuste os valores de entrada para novos estudos.
# Observação didática 40: ajuste os valores de entrada para novos estudos.
