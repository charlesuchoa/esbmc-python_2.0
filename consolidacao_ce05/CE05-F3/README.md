# CE05-F3 — auditoria e consolidação

A consolidação já foi executada e validada com os três pacotes de evidências originais. Nenhuma mutação nova foi executada. Preserve CE05-F0, CE05-F1 e CE05-F2 como fontes primárias.

## Conteúdo

- ce05_f3_consolidacao.py — auditoria reprodutível e consolidação, somente biblioteca padrão Python.
- resumo_ce05_f3.json — métricas, hashes dos pacotes de origem e diagnóstico.
- matriz_mutantes_ce05_f3.csv — 4.389 candidatos, incluindo 248 não executados por baseline FAIL; uma linha por job.
- metricas_por_programa.csv — 40 linhas, incluindo os programas não elegíveis.
- metricas_por_operador.csv — 96 operadores do universo de candidatos.
- diagnosticos_ce05_f3.csv — 619 inconclusivos/erro e 73 grupos de exceções em casos KILLED.
- auditoria_CE05_F2_F3.txt — parecer detalhado.
- interpretacao_para_dissertacao.md — texto proposto, não inserido na versão atual da dissertação.
- SHA256SUMS.txt — integridade dos arquivos deste pacote.

## Reprodução opcional

Extraia este pacote e execute a partir da pasta que contém o script, informando os caminhos dos três arquivos originais:

```bash
python ce05_f3_consolidacao.py \
  --f0 "/caminho/CE05-F0_20261216T023831558636Z_evidencias.tar(1).gz" \
  --f1 "/caminho/CE05-F1_20261216T025830303030Z_evidencias.tar.gz" \
  --f2 "/caminho/CE05-F2_20261216T031519830424Z_evidencias.tar.gz" \
  --output ce05_f3_reproducao
```

O diretório de saída deve ser novo. O script lê os compactados em memória e valida os hashes, sessões CE05-F0, resultados F1/F2 e checkpoints; não executa programas originais nem ferramentas. As cinco saídas de dados são reproduzíveis byte a byte. O relatório e texto acadêmico são interpretações produzidas nesta auditoria e não são gerados pelo script.
