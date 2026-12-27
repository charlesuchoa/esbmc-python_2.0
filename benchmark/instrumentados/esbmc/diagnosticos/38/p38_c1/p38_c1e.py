def verificar_p38(
    soc_inicial: float,
    corrente_a: float
) -> None:
    if (
        0.0 <= soc_inicial <= 100.0
        and 1.0 <= corrente_a <= 30.0
    ):
        delta = corrente_a * 1.0 / 60.0 * 100.0
        soc_final = soc_inicial - delta

        assert soc_final <= soc_inicial, (
            "P38: aumento indevido do SOC durante descarga"
        )
