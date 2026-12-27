def atualizar_soc(
    soc_inicial: float,
    corrente_a: float
) -> float:
    delta = corrente_a * 1.0 / 60.0 * 100.0
    return soc_inicial - delta


def verificar_p38(
    soc_inicial: float,
    corrente_a: float
) -> None:
    if (
        0.0 <= soc_inicial <= 100.0
        and 1.0 <= corrente_a <= 30.0
    ):
        soc_final = atualizar_soc(
            soc_inicial,
            corrente_a
        )

        assert soc_final <= soc_inicial, (
            "P38: aumento indevido do SOC durante descarga"
        )
