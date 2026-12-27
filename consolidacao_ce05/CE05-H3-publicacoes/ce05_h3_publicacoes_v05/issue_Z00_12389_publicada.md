# [python][z3] Programa do triângulo de potências provoca "fp sorts expected encountered"

## Descrição
Um programa concreto do benchmark, derivado do cálculo do triângulo de potências em Engenharia Elétrica, é interrompido durante a codificação de operações de ponto flutuante. O reprodutor de 35 linhas foi o menor caso observado na campanha CE05-H2.

Na campanha CE05-H2b, três variantes menores foram executadas no ESBMC 8.9.0. Nenhuma reproduziu o mesmo diagnóstico: Z05 (14 linhas) e Z06 (9 linhas) retornaram VERIFICATION FAILED com uma assertiva de desenrolamento (unwinding assertion) presente; Z07 (6 linhas) retornou VERIFICATION SUCCESSFUL. Por esse motivo, preservou-se o reprodutor de 35 linhas, sem alegação de minimalidade global.

## Reprodutor
Salvar como `03_z3_fp_sorts_p12.py` (SHA-256 auditado: `e5a503f70a860badda0fbce531901f513491b512a07f00e18a6d20a4754187e2`). O arquivo original inclui duas linhas em branco no início.

```python


import math


def potencia_aparente(vrms, irms):
    return vrms * irms


def potencia_ativa(vrms, irms, fp):
    return vrms * irms * fp


def potencia_reativa(vrms, irms, fp):
    angulo = math.acos(fp)
    return vrms * irms * math.sin(angulo)


def triangulo_potencias(vrms, irms, fp):
    s = potencia_aparente(vrms, irms)
    p = potencia_ativa(vrms, irms, fp)
    q = potencia_reativa(vrms, irms, fp)
    return p, q, s


def main():
    casos = [(220, 10, 0.8), (127, 5, 0.95), (380, 20, 0.7)]
    print("=== Triângulo de Potências ===")
    for v, i, fp in casos:
        p, q, s = triangulo_potencias(v, i, fp)
        print(f"V={v} I={i} fp={fp} | P={p:.2f} W Q={q:.2f} var S={s:.2f} VA")


if __name__ == "__main__":
    main()
```

## Comando de execução
```bash
esbmc 03_z3_fp_sorts_p12.py --python /usr/bin/python3.12 --z3 --floatbv --unwind 20 --color never
```

No experimento, foram utilizados GNU timeout (60 s, com 5 s adicionais antes do encerramento forçado) e prlimit --as=4294967296.

Execução de referência no CPython:
```bash
python3.12 03_z3_fp_sorts_p12.py
```

Código de saída 0 no CPython 3.12.3.

## Comportamento esperado
O programa deve ser analisado sem interrupção interna por incompatibilidade de sorts. O CPython imprime os resultados numéricos do triângulo de potências. Caso o tratamento da formatação ou a exploração limitada não sejam suportados, espera-se um diagnóstico explícito, em vez de uma interrupção interna do solver.

## Comportamento observado
- ESBMC 8.8.0: código de saída 134 em três execuções (triagem inicial e duas confirmações).
- ESBMC 8.9.0: código de saída 134 em duas execuções com o mesmo diagnóstico.

```text
8.8:
ERROR: Z3 error fp sorts expected encountered
8.9:
ERROR: Z3 error fp sorts expected encountered
```

## Programa de controle
O caso Z04 apresentou VERIFICATION SUCCESSFUL em ambas as versões na campanha CE05-H2b:
```python
import math
def f(v: float, i: float, fp: float) -> float:
    return v * i * math.sin(math.acos(fp))
for v, i, fp in [(220.0, 10.0, 0.8), (127.0, 5.0, 0.95)]:
    assert f(v, i, fp) > 0.0
```

O programa de controle representa uma variante próxima, sem que se afirme equivalência entre os programas para todas as entradas. O resultado não permite isolar a causa-raiz da falha.

## Ambiente experimental
- ESBMC 8.8.0 (commit `63cdd6b913795b65e345b9f20748b5d86f6302b7`).
- ESBMC 8.9.0 (commit `90b1b58d16839b5de7a3698b1e9a14a6840c7a8c`).
- Ubuntu x86_64, Linux 6.8.0-155-generic, CPython 3.12.3.
- Backend Z3, limite de 60 s por execução e 4 GiB de RLIMIT_AS. Z3 v4.13.3 quando a versão do solver é exibida; erros de conversão podem ocorrer antes da chamada ao solver.

## Relatos relacionados e escopo
As issues fechadas #9841, #5129, #5103 e #6895 registram diagnósticos relacionados de incompatibilidade envolvendo sorts de ponto flutuante. A issue fechada #7074 registra a mesma mensagem de erro observada no Z00, mas em um programa que chama um parâmetro de uma expressão lambda. A issue #12388, oriunda do mesmo benchmark, registra o diagnóstico distinto "rm and fp sorts expected encountered" em uma função trigonométrica com entrada simbólica.

As buscas por math.acos associada a fp sorts, power triangle e triangulo_potencias não retornaram relatos correspondentes. O presente caso envolve chamadas de funções, cálculos de potência, uma lista de tuplas e formatação de resultados. Ainda não foi estabelecido qual construção desencadeia a falha nem se a causa-raiz é compartilhada com outros relatos.

Este caso é apresentado como um reprodutor adicional, oriundo de um benchmark acadêmico reprodutível. Solicita-se a avaliação dos mantenedores quanto à possível relação com os relatos anteriores. Não se afirma que se trata de um defeito independente nem de uma violação da propriedade funcional.
