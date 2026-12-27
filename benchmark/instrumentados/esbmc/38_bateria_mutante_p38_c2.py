def atualizar_soc(
    soc_inicial: float,
    corrente_a: float,
    capacidade_ah: float,
    tempo_h: float
) -> float:
    return soc_inicial + (
        corrente_a * tempo_h / capacidade_ah * 100.0
    )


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
            corrente_a,
            60.0,
            1.0
        )

        assert soc_final <= soc_inicial, (
            "P38: aumento indevido do SOC durante descarga"
        )
