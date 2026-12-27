def verificar_p39(
    v_ant: float,
    p_ant: float,
    v_atual: float,
    p_atual: float
) -> None:
    if (
        10.0 <= v_ant <= 30.0
        and 0.0 <= p_ant <= 200.0
        and 10.0 <= v_atual <= 30.0
        and 0.0 <= p_atual <= 200.0
    ):
        if p_atual > p_ant and v_atual < v_ant:
            delta_p = p_atual - p_ant
            delta_v = v_atual - v_ant
            assert delta_p > 0.0
            assert delta_v < 0.0
