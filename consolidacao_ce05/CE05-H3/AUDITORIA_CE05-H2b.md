# CE05-H.2b — Auditoria final da confirmação complementar

**Data:** 17/12/2026 (Manaus; carimbo do arquivo em UTC: 18/12/2026).
**Arquivo:** CE05-H2b_20261218T000058797065Z_evidencias.tar.gz.
**SHA-256:** 141a145ebc240e3f8e1e020a045cc126395108b580e5eb2919f78439d884906b.
**Pacote antecedente:** CE05-H2; SHA-256 02e85b5d36b4f93a6fe61a329e2dba1f4f54dd831fb0a6635319e287d513cdfc.

## Integridade e reprodutibilidade
- 176/176 hashes do manifesto conferidos, cobrindo todos os arquivos regulares exceto o próprio manifesto.
- 14/14 fontes executadas correspondem ao hash do plano, sem alteração; 17/17 registros de execução foram confrontados com logs, código de retorno, hash da fonte e classificação recalculada.
- 17/17 smoke tests CPython PASS (uma entrada concreta nos modelos simbólicos, não exaustiva).
- Binários 8.8.0 e 8.9.0 (commits e SHA-256 do H2) íntegros, 80 arquivos do benchmark declarados intactos antes/depois; executor idêntico ao distribuído.
- 17/17 execuções concluídas no perfil planejado, nenhuma confirmação adicional Z00 foi acionada (nenhuma redução preservou sua assinatura).

## Resultado da confirmação complementar (somente ESBMC 8.9.0)

| Caso | Execuções | Código | Resultado |
|---|---:|---:|---|
| F01 | 2 | 6 | passing a float to an int parameter is not supported; CONVERSION ERROR |
| A00 | 2 | 6 | Unsupported: abs() of the smallest int; CONVERSION ERROR |
| H01 | 2 | 134 | Sort mismatch at argument #1 for function (declare-fun struct_type_complex ...); BitVec 64 supplied instead of FP |
| T04/T06/C04/F03/F04/Z04/R03/A03 | 8 | 0 | VERIFICATION SUCCESSFUL |
| Z05/Z06 | 2 | 1 | VERIFICATION FAILED; unwinding assertion present; assinatura de Z00 não reproduzida |
| Z07 | 1 | 0 | VERIFICATION SUCCESSFUL; assinatura Z00 não reproduzida |

F01 e A00: mesmo diagnóstico nas versões 8.8.0 e 8.9.0, mas mudança de retorno 254 para 6; confirmação adicional elimina a pendência do H2. H01: três execuções 8.9.0 com o mesmo diagnóstico/retorno somando H2 e H2b; na 8.8.0, H2 apresentou rc 254 e TypeError: Python expression nesting exceeded recursion limit of 512. O SIGSEGV histórico do P11 não foi reproduzido; trata-se de um novo diagnóstico observado na 8.9.0, não demonstra regressão da causa-raiz.

Os controles 8/8 bem-sucedidos em cada versão dentro dos perfis adotados reforçam a evidência diferencial, sem estabelecer equivalência semântica com os reprodutores.

## Síntese H2 + H2b
36 triagens 8.8, 12 confirmações 8.8, 15 comparações 8.9, 7 confirmações 8.9 e 17 ensaios H2b: 87 invocações do ESBMC, além de CPython. Sete reprodutores confirmados em 8.9, dos quais seis com mensagem correspondente em 8.8.

| ID | Família diagnóstica | Linhas | Retorno 8.8 | Retorno 8.9 | Execuções concordantes 8.9 |
|---|---|---:|---:|---:|---:|
| C01 | cmath.phase pointer/struct | 7 | 134 | 134 | 2 |
| H01 | Z3 struct_type_complex | 10 | 254 (outro diagnóstico) | 134 | 3 |
| R00 | Z3 RM/FP sorts | 9 | 134 | 134 | 2 |
| Z00 | Z3 FP sorts | 35 | 134 | 134 | 2 |
| T02 | Perda de tipo aritmético | 5 | 1 | 1 | 2 |
| F01 | float/int | 4 | 254 | 6 | 3 |
| A00 | abs() menor inteiro | 7 | 254 | 6 | 3 |

Não concluir que são sete causas-raiz ou sete bugs novos. Casos de retorno 1 por assertiva interna são diagnósticos do verificador, não contraexemplos funcionais; 6 são erros de conversão, distintos de abortos 134. Z00 permanece o menor candidato observado, sem prova de minimalidade global. Os resultados e controles da H2b não alteram retroativamente as campanhas CE05 anteriores.

## Busca de duplicatas
A busca pública no GitHub em 17/12/2026 pelos termos "struct_type_complex" e "complex" "sort mismatch" em issues do repositório esbmc/esbmc mostrou 0 resultados para cada consulta. Não se estabelece inexistência de duplicatas em outras formulações/PRs. Triagem anterior de C01, T02, F01, R00, Z00 e A00 consta em AUDITORIA_CE05-H2.md.

## Encaminhamento
CE05-H.1, CE05-H.2 e CE05-H.2b concluídas. CE05-H.3: sete relatos técnicos em inglês e sete reprodutores exatos, prontos para revisão. Priorizar C01 e H01 (nova issue proposta para cada um); R00/Z00 e T02 como casos de famílias relacionadas; F01/A00 como possíveis contribuições a #8314 e #10331, respectivamente. Nenhuma publicação realizada. Somente após submissão e registro efetivo de URLs/IDs (ou decisão fundamentada de não publicar duplicatas) será concluída a CE05-H.3 e consolidada H.4.
