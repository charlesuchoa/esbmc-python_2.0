# Auditoria independente — CE05-H.1

Data de auditoria: 17/12/2026. Arquivo recebido:
`CE05-H1_20261217T023259641714Z_evidencias.tar.gz`.
SHA-256: bfd891c1a3e782621e6066e125e1e3163f4c8fe35bf043905376657a28c98b5d.

## Integridade
- 534/534 hashes do manifesto do pacote conferidos, cobertura de todos os
  arquivos regulares exceto o próprio manifesto.
- Executor, manifesto e fontes incorporadas correspondem byte a byte ao
  pacote distribuído; os 41 snapshots correspondem aos SHA-256 do plano.
- 23/23 modelos históricos localizados por hash. 41/41 execuções registradas;
  41/41 classificações recalculadas dos logs brutos e códigos de retorno;
  41/41 smoke tests CPython com sucesso (não equivalência semântica).
- 80/80 fontes declaradas intactas antes e depois, HEAD do repositório
  627443ad57a5a8c967d7e0fe84c1926db0179451, sem alterações no preflight.
- ESBMC 8.8.0, commit 63cdd6b913795b65e345b9f20748b5d86f6302b7,
  SHA-256 ff49af6b708bd0e5df3f6dd40f6db34f28dec3acee19812676e70414c934a0f1.
  Python 3.12.3; 4 GiB RLIMIT_AS.

## Resultados
Dos 41 casos: 13 reproduções exatas, 12 inconclusivos por recursos
(10 timeout, 2 memória), 8 outros diagnósticos, 6 assinaturas não observadas
e 2 casos de revisão histórica. Estes grupos são mutuamente exclusivos.
12/12 casos CE05-D reproduziram a assinatura e o código de saída.
Dos 23 modelos históricos CE03-E2/E3, 11 ficaram inconclusivos por recursos,
8 apresentaram outros diagnósticos, 2 não observaram a assinatura,
2 são revisão diagnóstica; nenhum reproduziu a assinatura histórica alvo.
Os seis probes geraram uma reprodução exata, quatro assinaturas não
observadas e um caso de memória. Somatório de tempos das baselines:
877,181 s; não representa toda a duração da campanha.

| Família | Caso da redução automática | Linhas antes/depois | Retorno | Confirmações |
|---|---|---:|---:|---:|
| Perda de tipo | D_P21_lote_inicial | 38/35 | 1 | 2/2 |
| cmath.phase pointer/struct | D_P14_lote_inicial | 40/37 | 134 | 2/2 |
| float para parâmetro int | D_P05_originais | 43/40 | 254 | 2/2 |
| Z3 fp sorts expected | D_P12_originais | 38/35 | 134 | 2/2 |

As quatro reduções foram auditadas contra os logs e hashes; 32 tentativas
(8 por família), quatro aceitas, oito repetições finais concordantes.
Foram reduções limitadas, não prova de minimalidade. A sonda PROBE_03,
seis linhas, reproduziu a mensagem float/int com retorno 254,
constituindo candidato mais curto já observado, ainda a confirmar.

## Triagem dos históricos
- E2_P11 e E2_P23: SIGSEGV anterior não reproduzido na janela de 60 s
  (timeout). E3_P06–P08/P30: timeout; E2_P06: memória; não concluir correção.
- E2_P13/P20/P21/P40: tipo perdido em lugar da falta de math.pi; sonda
  PROBE_04 bem-sucedida. Não significa correção de todos os modelos.
- E2_P36: novo erro Z3 "rm and fp sorts expected encountered", retorno
  134, distinto da mensagem de P12; investigar sem presumir causa comum.
- E2_P30: "Unsupported: abs() of the smallest int, whose result is too
  large to represent", retorno 254; investigar como limitação, não
  registrar como bug confirmado sem redução e controles.
- E3_P27: contrapropriedade de não negatividade na modelagem de exp;
  investigar separadamente, não contabilizar como reprodução de JSON.
- D_P21/P37: VERIFICATION FAILED refere-se à assertiva interna "Unsupported:
  arithmetic on a value whose type was lost", e não ao defeito funcional.
- Nenhum problema identificado foi publicado no GitHub.

## Próximo passo
CE05-H.2: candidatos manuais, controles, duas repetições do candidato
mais curto observado por família. Testar release 8.8.0 e, com binário
separado, release 8.9 (publicada em 16/12/2026, commit
90b1b58d16839b5de7a3698b1e9a14a6840c7a8c), que informa correções na
inferência de tipos e no frontend Python. Comparação exige o mesmo código,
argumentos e orçamento; mudança de diagnóstico não prova correção.
Fonte pública: https://github.com/esbmc/esbmc/releases/tag/v8.9
