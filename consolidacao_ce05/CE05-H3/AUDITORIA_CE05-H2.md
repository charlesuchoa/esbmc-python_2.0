# CE05-H.2 — Auditoria e triagem para issues
PPGEE/UFAM – Francisco Charles Uchoa de Lima
Data local da execução: 17/12/2026. Pacote: CE05-H2_20261217T225608749073Z_evidencias.tar.gz.
SHA-256: 02e85b5d36b4f93a6fe61a329e2dba1f4f54dd831fb0a6635319e287d513cdfc.

## Integridade e ambiente
- 627/627 arquivos verificados pelo manifesto, cobrindo todos os arquivos regulares exceto o próprio manifesto.
- Executor e conteúdo do pacote correspondem ao ZIP enviado. 36 fontes com hash do plano, 36 classificações de triagem reavaliadas independentemente a partir de stdout/stderr e retorno. 12 confirmações 8.8 e 15 comparações 8.9, incluindo 7 repetições adicionais, verificadas; 70 invocações ESBMC no total. Todos os smoke tests registrados como PASS.
- 80 fontes declaradas intactas antes/depois; HEAD 627443ad57a5a8c967d7e0fe84c1926db0179451, estado limpo no preflight. Binários e snapshots íntegros.
- Versão referência 8.8.0: commit 63cdd6b913795b65e345b9f20748b5d86f6302b7; SHA-256 ff49af6b708bd0e5df3f6dd40f6db34f28dec3acee19812676e70414c934a0f1.
- Versão comparativa 8.9.0: commit 90b1b58d16839b5de7a3698b1e9a14a6840c7a8c; SHA-256 6207f6462ba081245d54c539dbf1b428da430edd8b88c8f090328c2822912594.
- Python 3.12.3; Linux 6.8.0-155-generic x86_64; Z3 v4.13.3 onde a versão do solver aparece; limite 4 GiB RLIMIT_AS; timeout 60 s ou 120 s para retestes históricos.

## Triagem 8.8
36 casos: 10 assinaturas exatas; 13 assinaturas não reproduzidas; 8 controles bem-sucedidos; 5 inconclusivos por recursos (4 timeout, 1 memória).
Seis famílias com candidato confirmado adicionalmente duas vezes. Não são seis causas-raiz comprovadas.

| Família | Reprodutor | Linhas | Código 8.8 | Código 8.9 | Observações 8.9 |
|---|---|---:|---:|---:|---|
| Perda de tipo | T02 | 5 | 1 | 1 | Assinatura exata em 2 execuções |
| cmath.phase | C01 | 7 | 134 | 134 | Assinatura exata em 2 execuções |
| float/int | F01 | 4 | 254 | 6 | Mesmo texto de diagnóstico em 1 execução; novo retorno |
| FP sorts | Z00 | 35 | 134 | 134 | Assinatura exata em 2 execuções |
| RM e FP sorts | R00 | 9 | 134 | 134 | Assinatura exata em 2 execuções |
| abs() min int | A00 | 7 | 254 | 6 | Mesmo texto de diagnóstico em 1 execução; novo retorno |

A seleção de cada candidato foi limitada aos exemplos testados, não demonstra minimalidade global.
A alteração do código de saída em F01 e A00 impede a classificação exata do controlador original, mas a mensagem correspondente permanece no log. Ambas as execuções 8.9 acrescentam ERROR: CONVERSION ERROR. As notas da release v8.9 descrevem mudanças no tratamento de erros de conversão (https://github.com/esbmc/esbmc/releases/tag/v8.9); não se pode deduzir a causa específica da mudança apenas pelos logs. O pacote CE05-H2b permite confirmar os retornos novos e controles 8.9.

## Retestes históricos
- H01 (P11): 8.8 outro erro 254; 8.9 sort mismatch relacionado a struct_type_complex (134). Novo diagnóstico observado uma vez; não confundir com SIGSEGV histórico ou com os outros dois textos de sorts. Reteste 8.9 proposto no H2b.
- H02 (P23): 8.8 timeout; 8.9 VERIFICATION SUCCESSFUL no perfil testado.
- H03 (P06): exaustão de memória em ambas.
- H04 (P30): 8.8 timeout; 8.9 VERIFICATION SUCCESSFUL no perfil testado.
- H05 (P32): 8.8 timeout; 8.9 perda de tipo.
- Nenhum SIGSEGV histórico, JSON type_error.305 ou erro de conversão JSON alvo foi reproduzido nos retestes H2. Não afirmar correção universal. Comando dos retestes: flags explícitas --unwind 20 --floatbv; diferente dos perfis históricos CE03.
- Os 8 controles são de 8.8; os controles 8.9 ficarão documentados separadamente no H2b.

## Busca de duplicatas (GitHub, observações de página pública)
Busca na coleção esbmc/esbmc issues em 17/12/2026, incluindo abertos/fechados. Relatos de mesma mensagem não provam mesma causa.
- cmath.phase e "type mismatch" cmath: 0 resultados em cada busca; candidato a nova issue.
- "passing a float to an int parameter": 4 resultados (#10624, #10228, #8314, #8222). #8314 está fechada, descreve inferência em chamadas com tipos distintos, incluindo a recusa de float após int. F01 é caso adicional de lista mista em laço; preferir comentário/follow-up a duplicação.
- "arithmetic on a value whose type was lost": 7 resultados (#10438, #10234, #9942, #9929, #9797, #9587, #9319). #10438 fechada explica caso de callee não tipado em cópias por tipo; T02 tem forma diferente.
- "fp sorts expected": 6 resultados (#9841, #8485, #7074, #6895, #5129, #5103). #9841 fechada envolve método sem anotação invocado via self; #5129 fechada aborda resolução de tipos em listas aninhadas. Z00/R00 têm formas diferentes, mas não estabelecer causa-raiz distinta.
- "abs() of the smallest int": #10331 fechada, erro de conversão em argumento de chamada com abs(nondet_int), relacionado ao A00, que envolve round e residual float.
A busca não garante ausência de outras issues/PRs relevantes; antes de submissão, revisar com o orientador ou mantenedores. Links das issues relacionadas constam nos rascunhos.

## Encaminhamento
CE05-H.2 execução principal concluída. H2b: confirmação focalizada de F01/A00/H01, controles 8.9 e tentativa curta de reduzir Z00; não repetir 36 casos.
CE05-H.3: seis rascunhos em inglês preparados, ainda NÃO publicados. Priorizar C01 e R00/Z00 pelos abortos; T02 como limitação/falso resultado da assertiva interna (não falha funcional); F01/A00 como casos relacionados, aguardar confirmação antes de submissão.
CE05-H.4: consolidar IDs/URLs efetivamente publicados ou comentários, respostas e evidências; CE05-I, publicação GitHub/Zenodo somente após revisão.
