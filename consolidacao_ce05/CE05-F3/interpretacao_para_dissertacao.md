# Texto proposto para a seção de testes de mutação do capítulo experimental

## Procedimento experimental

A avaliação complementar da capacidade de detecção dos testes baseados em propriedades empregou o Cosmic Ray 8.9.0 para gerar mutantes de primeira ordem sobre os 40 programas originais do benchmark. Foram mantidos o interpretador Python 3.12.3, o Hypothesis 6.170.34 e as propriedades congeladas da campanha CE03-D, com semente 20261208, limite de 1.000 exemplos e timeout de 60 s por execução do teste. A linha de base foi verificada antes da avaliação dos mutantes, permitindo distinguir violações já observadas nos programas originais de falhas introduzidas pelas mutações.

Foram gerados 4.389 candidatos. Os programas P21 e P23 apresentaram violações na linha de base e, por esse motivo, seus 248 candidatos não compuseram o escopo elegível do escore de mutação. Os 4.141 candidatos restantes, associados a 38 programas, foram processados em uma campanha piloto com 179 candidatos e uma campanha ampliada com outros 3.962, sem sobreposição entre seus identificadores. As listas de mutações, versões das ferramentas, cópias das fontes, resultados individuais, contraexemplos e hashes SHA-256 foram preservados para permitir auditoria e reprodução.

## Resultados

| Classificação | Quantidade | Percentual dos 4.141 elegíveis |
|---|---:|---:|
| KILLED | 610 | 14,73% |
| SURVIVED | 2.912 | 70,32% |
| INCONCLUSIVE | 618 | 14,92% |
| TOOL_ERROR | 1 | 0,02% |
| Total | 4.141 | 100,00% |

Considerando apenas os 3.522 resultados conclusivos, o escore de mutação condicionado foi de 17,32%, obtido pela razão entre os 610 mutantes detectados e a soma dos mutantes detectados e sobreviventes. Em relação à totalidade dos 4.141 candidatos elegíveis, a fração de detecção correspondeu a 14,73%. A apresentação simultânea das duas métricas evidencia o efeito dos resultados não conclusivos sobre a interpretação do indicador. Todos os 38 programas elegíveis apresentaram ao menos um mutante detectado, embora a distribuição dos escores entre os programas tenha sido heterogênea.

## Análise crítica

O resultado evidencia que a detecção de defeitos pelos testes baseados em propriedades depende do poder discriminativo e do escopo das propriedades adotadas. Por exemplo, a propriedade do P01 verifica diretamente a relação entre corrente, tensão e resistência, sem exercitar diretamente as demais funções de potência e energia. No P35, a propriedade verifica o comportamento da função de atuação no ponto de igualdade entre corrente e limiar, sem verificar diretamente a função de temporização. Assim, alterações em regiões não abrangidas por essas propriedades ou alterações que preservam a relação observada podem permanecer não detectadas. Contudo, os resultados não demonstram, por si mesmos, equivalência semântica ou a existência de um defeito observável para cada mutante sobrevivente.

Os 618 casos inconclusivos registraram exceções do tipo TypeError, que o protocolo congelado não contabiliza automaticamente como detecção quando tratadas isoladamente. Um caso adicional, associado ao P37, produziu TypeError durante o carregamento do módulo mutado, antes da execução da propriedade, e foi registrado como erro de execução sem resultado do worker. Essas classificações foram preservadas na consolidação. Em 73 casos detectados foram registrados grupos de exceções com múltiplas falhas, circunstância em que o arquivo JSON do worker preserva o último contraexemplo e os logs preservam as demais falhas.

A campanha automática deve ser interpretada separadamente da avaliação dos defeitos semeados manualmente e das verificações por outras técnicas. Os resultados de mutação caracterizam a capacidade das propriedades congeladas avaliadas com Hypothesis neste benchmark, não constituindo uma medição direta do escore de mutação da abordagem híbrida completa. Essa distinção é necessária para evitar a atribuição de resultados de uma técnica ao conjunto de técnicas integradas pela metodologia.

## Ameaças à validade

A seleção das propriedades, os operadores de mutação e os domínios de entrada condicionam os resultados. A ausência de uma análise de equivalência dos mutantes impede tratar todos os sobreviventes como falhas não detectadas. Além disso, a exclusão de P21 e P23 restringe as métricas ao conjunto com linha de base aprovada, enquanto as classificações inconclusivas e de erro de execução reduzem a fração de resultados que podem ser interpretados de maneira conclusiva. Portanto, os escores não devem ser generalizados para outros programas ou configurações sem experimentos adicionais.
