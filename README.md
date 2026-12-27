# Verificação híbrida de programas Python

Artefatos da dissertação **Verificação híbrida de programas Python: análise estática, testes baseados em propriedades e bounded model checking**.

Francisco Charles Uchoa de Lima — Programa de Pós-Graduação em Engenharia Elétrica, Universidade Federal do Amazonas (PPGEE/UFAM).

## Objetivo e escopo

Avaliar experimentalmente a complementaridade entre análise estática (Bandit e Flake8), testes baseados em propriedades (Hypothesis) e bounded model checking (ESBMC-Python), empregando programas de Engenharia Elétrica e Eletrônica. O estudo caracteriza o uso das ferramentas e suas limitações observadas; não propõe alterações no ESBMC.

- 40 programas originais e 40 arquivos do lote inicial, 56 casos distintos e 16 defeitos semeados manualmente. Os 80 arquivos congelados são preservados byte a byte.
- CE05-C: 224 execuções previstas e concluídas; as propriedades do Hypothesis detectaram os 16 defeitos semeados, com 16 originais pareados aprovados.
- CE05-D: verificação de 56 programas completos; CE05-E: 32 modelos instrumentados. Resultados sobre modelos instrumentados não equivalem a provas integrais dos programas.
- CE05-F/G: 4.389 mutantes automáticos gerados; 248 excluídos devido a violações na baseline, 4.141 elegíveis, dos quais 610 mortos, 2.912 sobreviventes, 618 inconclusivos e um erro de ferramenta. O mutation score condicionado a resultados conclusivos foi 17,32% (610/3.522); a proporção de mortos entre todos os elegíveis foi 14,73% (610/4.141). Esses indicadores avaliam as propriedades do Hypothesis, não toda a metodologia híbrida. A equivalência dos sobreviventes não foi determinada.
- CE05-H: sete reprodutores confirmados em ESBMC 8.9, quatro relatos publicados no repositório oficial; os casos não submetidos também são documentados. Não se infere que sejam sete defeitos independentes ou que os mantenedores tenham confirmado as causas.

## Organização dos artefatos

| Diretório ou arquivo | Conteúdo |
| --- | --- |
| `originais/`, `lote_inicial/` | Conjuntos de programas congelados |
| `scripts/`, `ambiente/`, `config/` | Executores e configuração |
| `evidencias_disponiveis/` | Evidências históricas selecionadas |
| `benchmark/` | Complementos experimentais, modelos, executores e resultados resumidos |
| `consolidacao_ce05/` | Consolidações das campanhas C, F3, G e H |
| `REPRODUCAO.md` | Integridade, configuração e instruções de execução |
| `NOTA_ARTEFATOS.md` | Proveniência e limites do acervo |
| `SHA256SUMS_PUBLICACAO.txt` | Manifesto da árvore de divulgação, exceto o próprio manifesto |

## Execução inicial

A partir da raiz do repositório, em Ubuntu com Python 3.12.3 (ambiente experimental de referência):

```bash
sha256sum -c SHA256SUMS_PUBLICACAO.txt
python3 -m venv .venv
source .venv/bin/activate
python scripts/configurar_ambiente.py
python scripts/executar.py --ferramenta python --conjunto originais --id 01 --timeout 30
python scripts/executar.py --ferramenta python --conjunto lote_inicial --id 01 --timeout 30
```

A primeira execução deve concluir normalmente; a segunda deve registrar ZeroDivisionError. Trata-se de demonstração de execução, não de nova medição da campanha nem de prova formal. Consulte [REPRODUCAO.md](REPRODUCAO.md) antes de executar outras técnicas.

## Relatos no ESBMC

C01 [#12386](https://github.com/esbmc/esbmc/issues/12386), H01 [#12387](https://github.com/esbmc/esbmc/issues/12387), R00 [#12388](https://github.com/esbmc/esbmc/issues/12388) e Z00 [#12389](https://github.com/esbmc/esbmc/issues/12389). A situação registrada em 17/12/2026 está no [relatório CE05-H.4](consolidacao_ce05/CE05-H4/RELATORIO_CE05-H4.md). As referências dos binários observados estão em [referências ESBMC](benchmark/ambiente/CE05-A/referencias_releases_esbmc.json).

## Citação e dados

Metadados de citação: [CITATION.cff](CITATION.cff). O depósito complementar de evidências volumosas é uma etapa distinta; o DOI será indicado somente após sua disponibilização. Não se pressupõe que todos os arquivos históricos estejam nesta árvore.
