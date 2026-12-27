# CE05-H.3 — Triagem final por relevância científica

Data de referência: 17/12/2026 (Manaus).

Orientação do pesquisador: relatos no repositório oficial do ESBMC em inglês; documentação do repositório científico pessoal em português do Brasil. Não criar novas issues para casos sem alta relevância científica demonstrável; preservar a evidência experimental.

## Critérios
- Diagnóstico reproduzível e distinto de mera recusa explícita em construção não suportada.
- Informação nova e útil aos mantenedores, considerando relatos existentes e possibilidade de causa compartilhada.
- Reprodutor, comandos, ambiente e resultados verificáveis.
- Relevância para os objetivos da dissertação, não quantidade de issues.
- Não contabilizar publicação como confirmação de defeito independente.

## Três casos preservados sem submissão

| Caso | Diagnóstico | Relato relacionado | Decisão |
|---|---|---|---|
| T02 | Unsupported: arithmetic on a value whose type was lost | https://github.com/esbmc/esbmc/issues/10438 | Preservar sem nova publicação |
| F01 | ERROR: passing a float to an int parameter is not supported | https://github.com/esbmc/esbmc/issues/8314 | Preservar sem nova publicação |
| A00 | ERROR: Unsupported: abs() of the smallest int, whose result is too large to represent | https://github.com/esbmc/esbmc/issues/10331 | Preservar sem nova publicação |

Os três relatos relacionados estavam fechados na última consulta. As quatro contribuições próprias (#12386, #12387, #12388, #12389) estavam abertas, sem comentários, na mesma consulta. Elas não serão modificadas retroativamente sem autorização específica. Não foram feitas alterações no código-fonte de nenhum repositório nesta ação.

## Conclusão operacional
Sete casos triados, quatro issues publicadas e verificadas, três casos mantidos como evidência científica sem submissão. Encaminhar à CE05-H.4 para consolidação. A revisão dos mantenedores e a identificação de causas-raiz continuam pendentes e não são requisitos para documentar os resultados observados. O repositório pessoal ainda não recebeu estes artefatos; publicação científica será organizada na CE05-I.
