def verificar_p39(
    v_ant: float,
    v_atual: float
) -> None:
    if (
        10.0 <= v_ant <= 30.0
        and 10.0 <= v_atual <= 30.0
        and v_atual < v_ant
    ):
        delta_v = v_atual - v_ant
        assert delta_v < 0.0
