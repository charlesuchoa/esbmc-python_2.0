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
        delta_p = p_atual - p_ant
        delta_v = v_atual - v_ant
        passo = 0.5
        perturbacao = 0.0

        if delta_p > 0 and delta_v > 0:
            perturbacao = passo
        elif delta_p > 0 and delta_v < 0:
            perturbacao = -passo
        elif delta_p < 0 and delta_v > 0:
            perturbacao = -passo
        elif delta_p < 0 and delta_v < 0:
            perturbacao = passo

        if p_atual > p_ant and v_atual < v_ant:
            assert perturbacao < 0.0
