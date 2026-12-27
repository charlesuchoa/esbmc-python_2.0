def verificar_p39(
    p_ant: float,
    p_atual: float
) -> None:
    if (
        0.0 <= p_ant <= 200.0
        and 0.0 <= p_atual <= 200.0
        and p_atual > p_ant
    ):
        delta_p = p_atual - p_ant
        assert delta_p > 0.0
