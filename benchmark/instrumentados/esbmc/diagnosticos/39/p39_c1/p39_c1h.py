"""P39 - Controle MPPT instrumentado."""


def decidir_perturbacao(
    v_ant: float,
    p_ant: float,
    v_atual: float,
    p_atual: float,
    passo: float
) -> float:
    delta_p = p_atual - p_ant
    delta_v = v_atual - v_ant
    if delta_p > 0 and delta_v > 0:
        return passo
    if delta_p > 0 and delta_v < 0:
        return -passo
    if delta_p < 0 and delta_v > 0:
        return -passo
    if delta_p < 0 and delta_v < 0:
        return passo
    return 0.0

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

            perturbacao = decidir_perturbacao(
                v_ant,
                p_ant,
                v_atual,
                p_atual,
                0.5
            )

            assert perturbacao < 0.0, (
                "P39: direcao incorreta da perturbacao MPPT"
            )
