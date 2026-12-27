# Instruções de reprodução

## Integridade e configuração inicial

Utilize uma cópia isolada da árvore de divulgação. O ambiente de referência é Ubuntu e Python 3.12.3. Confira o conteúdo antes de criar configurações e saídas locais:

```bash
sha256sum -c SHA256SUMS_PUBLICACAO.txt
python3 -m venv .venv
source .venv/bin/activate
python scripts/configurar_ambiente.py
```

O configurador usa o interpretador Python ativo e mantém ESBMC, CrossHair, Mopsa e Nagini desabilitados inicialmente. Não instala softwares nem substitui uma configuração existente. As configurações geradas e os resultados locais não integram o manifesto da distribuição. Não envie resultados brutos sem verificar caminhos, dados pessoais e direitos de divulgação.

## Teste inicial de execução

```bash
python scripts/executar.py --ferramenta python --conjunto originais --id 01 --timeout 30
python scripts/executar.py --ferramenta python --conjunto lote_inicial --id 01 --timeout 30
```

O P01 original (Lei de Ohm) deve produzir código 0 e relatório numérico; o P01 do lote inicial deve produzir código diferente de zero e ZeroDivisionError. Consulte `resultados/python/originais/execucoes.csv` e `resultados/python/lote_inicial/execucoes.csv`, junto aos JSON e logs correspondentes. O código de saída do executor não substitui a classificação da execução registrada.

## Dependências e demais campanhas

Para as ferramentas Python, os requisitos históricos estão em `ambiente/requirements.txt` e `benchmark/ambiente/CE05-A/requirements.txt`. A instalação pode ser realizada com:

```bash
python -m pip install -r ambiente/requirements.txt
```

A disponibilidade exata das versões e a instalação integral não são garantidas por este comando. Use ambientes separados quando os requisitos históricos divergirem. Não substitua versões silenciosamente em uma reprodução científica. Registre as versões instaladas e eventuais incompatibilidades.

Se houver ESBMC instalado, é possível criar uma configuração de demonstração em outro arquivo:

```bash
esbmc --version
python scripts/configurar_ambiente.py --esbmc "$(command -v esbmc)" --output config/ambientes.local.json
python scripts/executar.py --config config/ambientes.local.json --ferramenta esbmc --conjunto originais --id 01 --timeout 60
```

O comando utiliza Z3, representação floatbv e limite de desenrolamento 20. Trata-se de perfil demonstrativo: não substitui os perfis das campanhas, os controles de memória, a instalação e os hashes dos binários observados. A opção de demonstração não estabelece equivalência com a CE05-D. Utilize os registros CE05-A e CE05-H.4 para identificar os binários.

| Campanha | Pontos de partida |
| --- | --- |
| CE03/CE04 | `scripts/ce03_*.py`, `scripts/ce04_*.py` e registros históricos |
| CE05-C | `benchmark/ce05_c_executor/LEIA-ME_CE05-C.txt` e `consolidacao_ce05/CE05-C/` |
| CE05-D/E/E.1 | `benchmark/scripts/ce05_d.py`, `ce05_e.py` e `ce05_e1.py` |
| CE05-F/G | `benchmark/scripts/ce05_f0.py`, `consolidacao_ce05/CE05-F3/` e `consolidacao_ce05/CE05-G/` |
| CE05-H | `benchmark/ce05_h1_executor/`, `benchmark/ce05_h2_executor/`, `benchmark/ce05_h2b_executor/` e `consolidacao_ce05/CE05-H4/` |

Para as campanhas completas, consulte o perfil registrado, as propriedades congeladas, os argumentos, os limites de recursos e os pré-requisitos descritos nos executores. Alguns caminhos e hashes históricos precisam ser associados aos respectivos arquivos de origem; parte dos logs e bancos de sessão não está nesta árvore. Não execute diretamente comandos históricos com marcadores de prefixo. Não se declara reprodução integral de todas as campanhas apenas com esta distribuição.

## Interpretação

Diferencie violação de propriedade, erro da ferramenta, construção não suportada, limite de recursos e resultado conclusivo sob o perfil ensaiado. Para a avaliação de mutação, reporte os denominadores e os resultados inconclusivos explicitamente. Uma demonstração local não altera os resultados congelados.
