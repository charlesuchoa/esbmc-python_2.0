# CE05-G — Avaliação e escore de mutação

**Situação: CONCLUÍDA.** Avaliação analítica, a partir das evidências previamente
executadas e auditadas nas CE05-F0, F1, F2 e F3. Não houve nova execução de mutantes.

## Vínculo com o plano experimental

A CE05-C, encerrada mediante auditoria de 224 registros, confirmou a reprodução
dos resultados históricos com o executor de propriedades congeladas: 16/16
mutantes manuais detectados, os 16 originais pareados aprovados e violações nos
programas P21 e P23 sem mutação. A CE05-G formaliza a avaliação complementar
com mutantes automáticos prevista no planejamento, utilizando a consolidação F3.

O escore mede apenas os oráculos do **Hypothesis**, não a união híbrida com
Bandit, Flake8 e ESBMC. O resultado de 16/16 no conjunto manual não é
diretamente comparável ao escore do conjunto automático.

## Proveniência e integridade

A matriz CE05-F3 contém 4.389 IDs únicos e 96 operadores de mutação.
Os SHA-256 de cada entrada F0/F1/F2 coincidiram com os valores auditados
na CE05-F3. O pacote CE05-F3_consolidacao_evidencias.zip foi conferido contra
o hash da entrega original e seu manifesto interno. Os 4.389 registros,
as métricas de cada um dos 40 programas e dos 96 operadores foram recalculados
sem importar ou executar os códigos dos mutantes. As métricas se mantiveram
consistentes com as publicadas na CE05-F3.

- SHA-256 F3: `eabd65f6772b8acb461d4abec7180c083b418b0f831c059f21d80cd1d3990db8`
- SHA-256 matriz F3: `8d7d622237a0e045bec8e11335ecd8079cde928f4276f187d651211eb57731d0`
- Commit experimentado: `627443ad57a5a8c967d7e0fe84c1926db0179451`
- Propriedades congeladas: `a3a47b8c0730a2bed5fae6eca369df0435cac1651460bd2fed416b3ec227e516`

## Universo

4.389 candidatos gerados por Cosmic Ray 8.9.0 nos 40 programas originais.
P21 (125 candidatos) e P23 (123) já falharam na linha de base, portanto seus
248 candidatos foram excluídos conforme o critério prévio. Os 38 programas
elegíveis totalizaram 4.141 mutantes. O lote F1 (179) e F2 (3.962) não
possuem IDs repetidos. Todas as classificações foram preservadas.

| Classe | F1 | F2 | Total |
|---|---:|---:|---:|
| KILLED (detectado) | 10 | 600 | 610 |
| SURVIVED (sobrevivente) | 164 | 2748 | 2912 |
| INCONCLUSIVE | 5 | 613 | 618 |
| TOOL_ERROR | 0 | 1 | 1 |
| Total | 179 | 3962 | 4141 |

## Métricas formais

- K = 610 detectados.
- S = 2.912 sobreviventes.
- U = 619 resultados não conclusivos (618 inconclusivos e um erro de ferramenta).
- N = 4.141 elegíveis, com N = K + S + U.
- Conclusivos = K + S = 3.522.

**Escore condicionado aos resultados conclusivos**:
`MS_c = K / (K+S) × 100 = 610/3522 × 100 = 17,31970471%` (17,32%).

**Detecção confirmada no universo elegível**:
`D_e = K/N × 100 = 610/4141 × 100 = 14,73074137%` (14,73%).

**Fração conclusiva no universo elegível**:
`C_e = (K+S)/N × 100 = 3522/4141 × 100 = 85,05191983%` (85,05%).

O escore condicionado elimina apenas os resultados sem decisão K/S do seu
denominador; não significa que os mutantes inconclusivos sejam equivalentes.
Os sobreviventes podem incluir mutantes equivalentes ou alterações fora do
alcance da propriedade; equivalência semântica não foi demonstrada.
Os resultados inconclusivos não foram contabilizados como detectados.

## Distribuição por programa

Todos os 38 programas elegíveis tiveram ao menos um mutante detectado.
O escore condicionado variou de 1,33% em P03 (1/75 conclusivos) a 79,49%
em P11 (62/78 conclusivos; 36 inconclusivos; 114 elegíveis). Média macro
por programa de 18,42%, mediana de 12,13%. O escore global de 17,32% é
ponderado pelo número de conclusivos, não a média dos escores por programa.

Os 618 inconclusivos apresentaram TypeError, predominantemente associados à
substituição por operações incompatíveis com operandos numéricos. O único
TOOL_ERROR ocorreu em P37, com transformação da negação unária em complemento
de bits sobre float, antes do registro do executor; a classificação original
foi mantida. Não houve timeout. Foram registradas 3.019.206 chamadas de
propriedades e 6.280,72 s de duração dos controladores F1/F2.

## Interpretação para a dissertação

A reprodução integral dos 16 defeitos manualmente semeados pela CE05-C,
combinada à capacidade parcial de discriminação de mutantes automáticos,
reforça a necessidade de formular oráculos independentes dos defeitos conhecidos.
As métricas não demonstram superioridade universal de uma técnica e não
permitem inferir que todos os sobreviventes sejam defeitos reais. Também não
mensuram o ganho de detecção do pipeline integrado no conjunto de mutantes
automáticos. Guardar o resultado de 17,32% mesmo sendo inferior ao resultado
manual é importante para preservar a validade do estudo.

Para a versão final dos capítulos, usar os três percentuais acompanhados
dos respectivos denominadores. Incluir as limitações de oráculos autorais,
domínio do Hypothesis, operadores geradores, exclusões e equivalência não
estabelecida. Não modificar a referência manual de 16 defeitos.

## Arquivos de entrega

- ce05_g.py: consolidador reproduzível, somente leitura.
- resumo_ce05_g.json: proveniência, métricas e limitações.
- metricas_ce05_g_por_programa.csv, metricas_ce05_g_por_operador.csv,
  metricas_ce05_g_por_lote.csv: agrupamentos completos.
- fig_ce05_g_distribuicao.png e fig_ce05_g_por_programa.png: figuras derivadas.
- acompanhamento_campanhas_CE05.md: situação atualizada.

Reprodução: com o ZIP F3 original e o resumo JSON da auditoria CE05-C:
```bash
python3 ce05_g.py CE05-F3_consolidacao_evidencias.zip resumo_auditoria_ce05_c.json --out nova_ce05_g
```
Para as figuras, acrescentar `--charts` (requer Matplotlib). A execução não
reexecuta o benchmark. Os arquivos F0, F1, F2, F3 e CE05-C devem ser preservados
separadamente, para publicação e auditoria futura na CE05-I.
