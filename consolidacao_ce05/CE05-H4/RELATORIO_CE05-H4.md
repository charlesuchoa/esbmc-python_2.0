# CE05-H.4 — Consolidação científica
Francisco Charles Uchoa de Lima — PPGEE/UFAM
Dissertação: Verificação híbrida de programas Python: análise estática, testes baseados em propriedades e bounded model checking.
Data de referência: 17/12/2026 (Manaus).

## Escopo e rastreabilidade

A campanha CE05-H investigou diagnósticos da ferramenta de verificação, não defeitos funcionais presumidos dos programas analisados. Esta fase é exclusivamente documental: consolida auditorias, casos reduzidos, controles, decisões de triagem e os relatos efetivamente publicados. Nenhuma nova execução do ESBMC, alteração das fontes congeladas, issue, comentário, commit ou push foi realizado na H.4.

Os pacotes originais H.1, H.2, H.2b, o dossiê final H.3 e o registro cumulativo de publicações v05 foram novamente verificados, sem extração de executáveis ou alteração dos arquivos anteriores. Os cinco manifestos apresentaram cobertura integral dos arquivos regulares, excluído o próprio manifesto: respectivamente 534, 627, 176, 40 e 20 entradas. São 1.397 verificações de entradas, não necessariamente 1.397 arquivos distintos. Os hashes externos e as verificações internas encontram-se em verificacao_integridade.json. As evidências originais permanecem preservadas em antecedentes/. O arquivo status_issues.json registra a consulta atual ao GitHub, incluindo correspondência exata de título, corpo e autoria com os comprovantes arquivados.

Ambiente registrado nas campanhas: Python 3.12.3, Linux 6.8.0-155-generic x86_64, limite de memória de 4 GiB RLIMIT_AS; timeout de 60 s ou 120 s para retestes históricos conforme perfil. Z3 4.13.3 nos logs que informam a versão. HEAD experimental declarado: 627443ad57a5a8c967d7e0fe84c1926db0179451; 80 fontes declaradas intactas antes e depois. A comparação entre versões utiliza binários separados, identificados nos registros:

| ESBMC | Commit | SHA-256 do binário |
|---|---|---|
| 8.8.0 | 63cdd6b913795b65e345b9f20748b5d86f6302b7 | ff49af6b708bd0e5df3f6dd40f6db34f28dec3acee19812676e70414c934a0f1 |
| 8.9.0 | 90b1b58d16839b5de7a3698b1e9a14a6840c7a8c | 6207f6462ba081245d54c539dbf1b428da430edd8b88c8f090328c2822912594 |

## Resultados por subcampanha

- H.1: 41 casos de baseline (13 reproduções exatas, 12 inconclusivos por recursos, 8 outros diagnósticos, 6 assinaturas não observadas, 2 revisões históricas). Os 12 casos CE05-D do conjunto reproduziram a assinatura e o código de saída. Entre os 23 modelos históricos CE03, nenhum reproduziu o diagnóstico alvo (11 por recursos, 8 outros diagnósticos, 2 alvo não observado, 2 revisão histórica). Quatro reduções aceitas em 32 tentativas; oito repetições finais concordantes. Não se presume correção de ocorrências históricas não reproduzidas.
- H.2: 36 triagens em 8.8 (10 assinaturas exatas, 13 assinaturas não reproduzidas, 8 controles bem-sucedidos, 5 inconclusivos por recursos); 12 confirmações em 8.8; 15 comparações e 7 confirmações adicionais em 8.9. Total 70 invocações do ESBMC.
- H.2b: 14 fontes e 17 invocações em 8.9; confirmação focalizada de F01, A00 e H01, oito controles bem-sucedidos e três variantes de Z00 que não preservaram sua assinatura. Duas variantes apresentaram assertiva de desenrolamento e uma apresentou sucesso.
- H.2 + H.2b: 87 invocações do ESBMC, além dos smoke tests CPython. Sete reprodutores confirmados em 8.9; seis com mensagem correspondente em 8.8. Oito controles bem-sucedidos em cada versão, considerados apenas nos perfis testados. Smoke tests não demonstram equivalência semântica nem verificação da propriedade para todas as entradas.

## Matriz científica

| Caso | Linhas | ESBMC 8.8 | ESBMC 8.9 | Execuções concordantes 8.9 | Decisão |
|---|---:|---:|---:|---:|---|
| C01 — cmath.phase pointer/struct | 7 | 134 | 134 | 2 | Publicado: #12386 |
| H01 — Z3 struct_type_complex | 10 | 254 (outro diagnóstico) | 134 | 3 | Publicado: #12387 |
| R00 — Z3 RM/FP sorts | 9 | 134 | 134 | 2 | Publicado: #12388 |
| Z00 — Z3 FP sorts | 35 | 134 | 134 | 2 | Publicado: #12389 |
| T02 — perda de tipo em aritmética | 5 | 1 | 1 | 2 | Preservado, sem submissão |
| F01 — parâmetro int, argumento float | 4 | 254 | 6 | 3 | Preservado, sem submissão |
| A00 — abs() do menor int | 7 | 254 | 6 | 3 | Preservado, sem submissão |

C01, R00, Z00 e T02 reproduziram mensagem e código de retorno correspondentes nas duas versões. F01 e A00 mantiveram o diagnóstico, mas mudaram o retorno (254 para 6); a alteração não prova correção. H01 apresentou limite de recursão em 8.8 e sort mismatch em 8.9, não o SIGSEGV histórico do modelo P11. O retorno 134 nos quatro casos publicados registra aborto do processo no ambiente observado. T02 apresenta assertiva interna de operação cujo tipo foi perdido, não violação funcional. F01/A00 são recusas de conversão em 8.9. Os tamanhos são os menores candidatos observados dentro das reduções ensaiadas, não mínimos globais demonstrados.

## Publicações e triagem

As quatro publicações abaixo foram efetivadas e verificadas no repositório oficial, sob a conta charlesuchoa:

- C01: https://github.com/esbmc/esbmc/issues/12386
- H01: https://github.com/esbmc/esbmc/issues/12387
- R00: https://github.com/esbmc/esbmc/issues/12388
- Z00: https://github.com/esbmc/esbmc/issues/12389

Na consulta de 17/12/2026 (Manaus), todas estavam abertas e sem comentários. C01 e H01 foram publicados em inglês; R00 e Z00, em português, conforme autorização anterior específica. Para novas contribuições oficiais vale a orientação posterior de usar inglês integralmente. O repositório científico pessoal deve usar português do Brasil; código, comandos e mensagens originais são mantidos. Nenhum relato existente será alterado para adequar o idioma sem autorização específica.

T02, F01 e A00 não serão submetidos externamente nesta campanha, em atenção à triagem por relevância científica; são úteis como evidência das limitações observadas, mas não isolam causa nova. Relatos relacionados: #10438, #8314 e #10331. R00 e Z00 também têm relação diagnóstica com relatos anteriores; a identidade ou distinção causal não foi confirmada. A busca textual por duplicatas não é exaustiva. Os reprodutores, evidências e rascunhos permanecem arquivados. Não é objetivo maximizar o número de issues.

## Contribuição à dissertação e limites
A evidência distingue violações de propriedades funcionais, insucesso em tradução/conversão, falhas internas e limites de recursos, evitando contabilizar um aborto ou assertiva interna como defeito do programa. Os retestes comparativos e os controles melhoram a rastreabilidade da caracterização das limitações de ESBMC-Python, complementando a análise estática e os testes baseados em propriedades. Não foi produzida auditoria causal do frontend/SMT, prova de minimalidade global, garantia de ausência de duplicatas ou confirmação de correção pelos mantenedores. A avaliação por mutação CE05-G refere-se ao Hypothesis (17,32% considerando 610 mortos e 2.912 sobreviventes), não a um escore de toda a metodologia híbrida. A H.4 não altera CE05-G nem resultados anteriores.

O comentário LC-33 do orientador passa a contar com reprodutores reduzidos, comparação com a versão 8.9 e quatro URLs de relatos. O trecho LaTeX fornecido é uma proposta de inserção no Capítulo 4, não edição do Overleaf nem aceite formal pelo orientador. A redação mantém limites de inferência e não presume que todos os diagnósticos históricos sejam novos bugs. LC-35 (publicação de artefatos) depende de CE05-I; permanecem sob revisão as lacunas históricas registradas na revisão de 16/12, como identificação de binários/flags 8.4 e histórico de CE01 e Mypy. A conclusão operacional da H não depende de resposta imediata dos mantenedores; eventuais respostas serão registradas em versão posterior, sem reescrever a evidência congelada.

**Situação: CE05-H.4 e CE05-H concluídas como etapas experimentais/documentais; CE05-I pendente.** A consolidação científica definitiva para depósito e defesa requer integração textual, revisão do orientador, auditoria de divulgação e publicação verificável dos artefatos.
