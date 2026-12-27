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
            assert p_ant < p_atual
            assert v_ant > v_atual
