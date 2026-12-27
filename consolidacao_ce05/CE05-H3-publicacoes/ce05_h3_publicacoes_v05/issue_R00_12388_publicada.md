# [python][z3] Float simbólico em função trigonométrica provoca "rm and fp sorts expected encountered"

## Descrição
O programa instrumentado chama uma função auxiliar com um valor float simbólico finito, parâmetros literais de ponto flutuante e as funções math.radians e math.sin. Nas versões 8.8.0 e 8.9.0 do ESBMC, a execução é interrompida com um diagnóstico de incompatibilidade entre os sorts referentes ao modo de arredondamento (rounding mode) e ao ponto flutuante (floating-point).

## Reprodutor
Salvar como `04_z3_rounding_mode_fp_sorts.py` (SHA-256 auditado: `fbb67fd0893f0cbfad6acbcb2f01859765a603adb7665955e731ab4290282da3`).

```python
import math

def potencia_ativa(v1, v2, x, delta_graus):
    delta = math.radians(delta_graus)
    return v1 * v2 / x * math.sin(delta)

def verificar(a: float):
    if 0.8 <= a <= 1.2:
        assert potencia_ativa(a, 1.0, 0.1, 0.0) == 0.0
```

## Comando de execução
```bash
esbmc --python /usr/bin/python3.12 --z3 --function verificar --assign-param-nondet 04_z3_rounding_mode_fp_sorts.py
```

No experimento, foram utilizados GNU timeout (60 s, com 5 s adicionais antes do encerramento forçado) e prlimit --as=4294967296. O perfil historical_model não inclui as opções --unwind e --floatbv, de forma intencional, para preservar a configuração experimental original.

Execução de referência no CPython:
```bash
python3.12 -c "import runpy; runpy.run_path('04_z3_rounding_mode_fp_sorts.py')['verificar'](1.0)"
```

Código de saída 0 no CPython 3.12.3. Essa execução concreta representa apenas uma amostra do domínio de entrada.

## Comportamento esperado
Para valores finitos de a no intervalo [0.8, 1.2], math.radians(0.0) e math.sin(0.0) retornam zero. Com os demais parâmetros fornecidos, o resultado esperado é zero. A ferramenta deve verificar a assertiva sem erro interno de sorts. Caso a construção não seja suportada, espera-se um diagnóstico explícito de funcionalidade não suportada, em vez de uma interrupção interna.

## Comportamento observado
- ESBMC 8.8.0: código de saída 134 em três execuções (triagem inicial e duas confirmações).
- ESBMC 8.9.0: código de saída 134 em duas execuções com o mesmo diagnóstico.

```text
8.8:
ERROR: Z3 error rm and fp sorts expected encountered
8.9:
ERROR: Z3 error rm and fp sorts expected encountered
```

## Programa de controle
O caso R03 apresentou VERIFICATION SUCCESSFUL em ambas as versões na campanha CE05-H2b:
```python
def verificar(a: float):
    if 0.8 <= a <= 1.2:
        assert a * 0.0 == 0.0
```

O controle avalia uma estrutura de código próxima, sem que se afirme equivalência entre os programas para todas as entradas.

## Ambiente experimental
- ESBMC 8.8.0 (commit `63cdd6b913795b65e345b9f20748b5d86f6302b7`).
- ESBMC 8.9.0 (commit `90b1b58d16839b5de7a3698b1e9a14a6840c7a8c`).
- Ubuntu x86_64, Linux 6.8.0-155-generic, CPython 3.12.3.
- Backend Z3, limite de 60 s por execução e 4 GiB de RLIMIT_AS. Z3 v4.13.3 quando a versão do solver é exibida; erros de conversão podem ocorrer antes da chamada ao solver.

## Relatos relacionados e escopo
O mesmo diagnóstico foi relatado nas issues fechadas #9841, #5129, #5103 e #6895. Os casos envolvem, respectivamente, uma chamada de método via self com parâmetro sem anotação, operações de ponto flutuante sobre listas aninhadas (dois relatos) e a resolução de math.pi em modelos de cmath.

O reprodutor atual utiliza uma função auxiliar com entrada simbólica e funções trigonométricas de math, sem listas aninhadas ou chamadas a métodos via self. As buscas por math.radians associada a sort e math.sin associada a rm and fp sorts não retornaram relatos correspondentes. Isso não exclui uma causa-raiz compartilhada nem a existência de outros relatos relacionados.

Este caso é apresentado como um reprodutor adicional, oriundo de um benchmark acadêmico reprodutível. É o menor caso observado para essa família no conjunto avaliado, sem alegação de minimalidade global. Solicita-se a avaliação dos mantenedores quanto à possível relação com os relatos anteriores. Não se afirma que se trata de um defeito independente nem de uma violação da propriedade funcional.
