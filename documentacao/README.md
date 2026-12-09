# Benchmark de verificação formal — preparação v1

## Conteúdo

- `originais/`: os 40 programas fornecidos, preservados integralmente.
- `lote_inicial/`: 40 programas para a primeira rodada; 16 com **uma mutação semeada e documentada** e 24 idênticos aos originais.
- `corrigidos/`: **vazio intencionalmente** até analisar as saídas das ferramentas.
- `documentacao/manifesto.csv`: identifica cada mutação, sua natureza e hashes SHA-256.
- `scripts/executar.py`: registra comando exato, argumentos, SHA-256, UTC, duração, stdout, stderr, código de saída, timeout e metadados JSON.
- `config/ambientes.json`: modelos de comando, a confirmar em cada ambiente real.

## Regras metodológicas

1. A proporção 16/40 (40%) é **artificial e controlada**; não é prevalência natural de defeitos.
2. `sem_mutacao` não significa ausência comprovada de defeitos: os originais têm riscos próprios.
3. Nenhum `assert` ou contrato foi acrescentado aos 40 programas nesta etapa. Sem especificação, um verificador pode não encontrar nada, mesmo com defeito semeado.
4. Resultado do processo (`exit=0`, `exit=1`, `timeout`) **não é** automaticamente prova, falha de propriedade ou falso positivo.
5. As ferramentas têm requisitos diferentes. É preciso elaborar/adaptar especificações para ESBMC, CrossHair, Mopsa e Nagini e testar suporte antes da comparação.
6. Os arquivos corrigidos serão criados **somente após a primeira rodada de verificação e análise**.
7. Os defeitos foram selecionados de modo determinístico, por critérios de diversidade e clareza didática, **não por sorteio aleatório**.
8. Não se deve modificar os arquivos do lote após iniciar a coleta; use hashes para conferir integridade.

## Preparação no Ubuntu

```bash
cd ~/mestrado
unzip benchmark_verificacao_python_v1.zip
cd benchmark_verificacao_python_v1
python3 scripts/executar.py --ferramenta python --conjunto lote_inicial --id 01 --timeout 30
python3 scripts/executar.py --ferramenta python --conjunto lote_inicial --id todos --timeout 30
```

O executor Python é uma **triagem dinâmica**, não verificação formal. Pode produzir falhas esperadas em arquivos com mutação.

## Configurar os verificadores

Edite `config/ambientes.json` com os caminhos absolutos reais, flags adequadas e `habilitado: true` apenas após validar manualmente o comando de cada ferramenta. As configurações entregues para verificadores são **modelos não validados**, e não comandos garantidamente compatíveis. Para o Nagini, por exemplo, o código original sem tipos e contratos pode precisar de adaptação. CrossHair exige contratos para avaliar pós-condições. Para Mopsa e ESBMC, as opções variam conforme a instalação e o suporte Python.

Exemplo, **após configurar**:

```bash
python3 scripts/executar.py --ferramenta nagini --conjunto lote_inicial --id 01 --timeout 60
```

## Próxima etapa

Construir uma ficha de propriedade/oráculo para cada programa, preparar adaptações rastreáveis por ferramenta, executar a rodada inicial, classificar os achados e só então criar `corrigidos/`.
