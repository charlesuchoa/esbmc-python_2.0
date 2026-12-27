"""
P38 - Estimativa do estado de carga de bateria.
Modelo instrumentado ORIGINAL.

Propriedade:
Durante a descarga, o SOC bruto nao deve aumentar.

Variaveis simbolicas:
    soc_inicial: float em [0.0, 100.0]
    corrente_a: float em [1.0, 30.0]

Parametros fixos:
    capacidade_ah = 60.0
    tempo_h = 1.0

Escopo:
    Uma atualizacao do SOC antes da saturacao.
"""


def atualizar_soc(
    soc_inicial: float,
    corrente_a: float,
    capacidade_ah: float,
    tempo_h: float
) -> float:
    delta = corrente_a * tempo_h / capacidade_ah * 100.0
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
            corrente_a,
            60.0,
            1.0
        )

        assert soc_final <= soc_inicial, (
            "P38: aumento indevido do SOC durante descarga"
        )
