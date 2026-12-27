# CE05-C — Termo de encerramento e relatório de auditoria

**Situação: CONCLUÍDA — auditoria documental e de integridade aprovada.**

O pacote recebido foi executado no ambiente Ubuntu experimental em 16/12/2026,
22:10–22:11 (America/Manaus); os registros têm data 17/12/2026 em UTC.
A auditoria não executou novamente ferramentas nem código do benchmark.

## Integridade e completude
- Arquivo: CE05-C_20261217T021013310638Z_evidencias.tar.gz
- SHA-256: `f0b08c5df182495c102022b8ca0ed2293045ef8e23b4fafb9cf6dac52ada6357`
- 1.504 arquivos regulares, dos quais 1.503 cobertos e conferidos pelo manifesto
  SHA-256 (o manifesto não contém seu próprio hash).
- 80 fontes-base confirmadas byte a byte contra o manifesto congelado; 40 originais
  e 40 arquivos do lote inicial. Os hashes antes/depois declarados também coincidem.
- 224 chaves únicas, 56 casos distintos, 16 mutantes, 16 originais pareados e 24 sem mutação.
- Executor, propriedades, manifesto, histórico e referência de dependências recebidos
  idênticos à entrega CE05-C_executor.zip.
- Commit informado pelo executor: `627443ad57a5a8c967d7e0fe84c1926db0179451`; sem alterações rastreadas
  conforme o git status registrado. Não houve consulta independente ao remoto.
- Python 3.12.3, Bandit 1.9.4, Flake8 7.5.0, Hypothesis 6.170.34;
  pip freeze idêntico ao da CE05-F1.
- Kernel registrado 6.8.0-155-generic; o capítulo metodológico anterior indicava
  6.8.0-151-generic. A variação deve ser registrada, não ocultada.
- Conferência independente de comandos, duração, saída, logs, worker.json,
  results.json/CSV e registros individuais: 224/224.
- O histórico de comparação corresponde aos 224 registros da CE03-C/D extraídos
  da consolidação CE04-BC.

## Resultados

| Ferramenta | n | Resultado | Correspondência |
|---|---:|---|---:|
| CPython | 56 | 53 sem exceção, 3 com exceção | 56/56 |
| Bandit | 56 | 56 NO_FINDINGS | 56/56 |
| Flake8 | 56 | 31 sem alertas, 25 com alertas; 37 ocorrências | 56/56 |
| Hypothesis | 56 | 38 PASS e 18 FAIL | 56/56 |

CPython: P01, P31 e P35 mutantes resultaram em ZeroDivisionError. A exceção
nominal do P31 ocorre a jusante da mutação do RMS; ver a distinção no Cap. 4.
Flake8: 22 ocorrências E501 e 15 E741; diagnósticos idênticos nos 16 pares
original–mutante. Não são evidências diretas de detecção dos defeitos semeados.
Hypothesis: 16/16 mutantes detectados, 16/16 originais pareados passaram,
22/24 sem mutação passaram, P21/P23 falharam. As 40.021 chamadas, suas
contagens nos 56 casos e os 18 contraexemplos (entradas, tipo e mensagem)
coincidiram com o histórico. Tipos registrados no último testemunho: 17
AssertionError, 1 ZeroDivisionError. Não houve erro de ferramenta ou timeout.

## Custos registrados
Os tempos de parede dos controladores, sem confundir sua soma com o tempo
global da campanha, são apresentados a seguir. RSS máximo é pico por execução.

| Ferramenta | Histórico total (s) | CE05-C total (s) | Média (s) | Máximo (s) | RSS máx. (MiB) |
|---|---:|---:|---:|---:|---:|
| python | 1.096 | 1.120 | 0.020 | 0.023 | 9.50 |
| bandit | 10.783 | 11.045 | 0.197 | 0.244 | 26.88 |
| flake8 | 7.639 | 7.817 | 0.140 | 0.154 | 20.11 |
| hypothesis | 41.157 | 40.795 | 0.728 | 2.450 | 86.59 |

Soma dos tempos dos quatro grupos: 60.777392 s.
Duração do controlador completo: 63.474974 s.
Valores observados, sem inferência estatística de desempenho.

## Interpretação
A concordância de status e quantidade de achados foi 224/224; ela não implica
identidade de todo log, dos tempos ou dos comandos históricos da análise
estática, que não estavam disponíveis literalmente. CE05-C adotou comandos
explícitos (Bandit JSON e Flake8 isolado), manteve o oráculo congelado e reproduziu
os registros históricos. A confirmação documental não é uma reprodução cega
por outra equipe. A taxa de 16/16 diz respeito aos defeitos semeados, não
à corretude universal dos programas.

## Reproduzir a auditoria
```bash
python3 auditoria_ce05_c.py CE05-C_20261217T021013310638Z_evidencias.tar.gz \
  CE05-C_executor.zip --out nova_auditoria_ce05_c
```
O script usa biblioteca padrão Python e examina o arquivo compactado sem extraí-lo
nem executar programas nele contidos. O pacote atual contém o relatório, código
da auditoria, matriz de 224 registros, custos e resumo em JSON. O pacote original da
campanha deve permanecer preservado separadamente para a CE05-I.
