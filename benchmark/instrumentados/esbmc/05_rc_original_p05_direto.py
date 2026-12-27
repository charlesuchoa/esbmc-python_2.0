"""
P05-D - Diagnostico de conversao do ESBMC.

Objetivo:
Investigar se a chamada entre funcoes
contribui para a falha SIGSEGV.

Esta variante nao representa a dinamica
completa do circuito RC.
"""


def verificar_p05() -> None:
    vfonte = 12.0
    r = 10000.0
    c = 100e-6
    tempo = 0.0

    tau = r * c

    vc = vfonte * (1.0 - 1.0)

    assert vc == 0.0, (
        "P05: tensao inicial de carga diferente de zero"
    )
