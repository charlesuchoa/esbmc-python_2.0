# Benchmark de verificação híbrida de programas Python

Autor: Francisco Charles Uchoa de Lima — UFAM/PPGEE.

**Pacote preliminar de publicação**, não é a cópia integral do repositório experimental. Os 80 códigos-base foram conferidos contra o manifesto (40 originais e 40 do lote, 56 casos distintos). Os relatórios históricos disponíveis foram preservados em `evidencias_disponiveis/`, sem reconstruir logs ausentes. Caminhos absolutos nos relatórios são históricos e podem não existir nesta cópia.

## Execução (Ubuntu, Python 3.12.3)

```bash
cd benchmark_verificacao_python_v1
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r ambiente/requirements.txt
sha256sum -c SHA256SUMS.txt
python originais/01_lei_de_ohm_circuito_cc.py
python lote_inicial/01_lei_de_ohm_circuito_cc.py
python -u scripts/ce03_d.py
```

O mutante P01 pode terminar com exceção esperada. CE03-D usa seed 20261208, max_examples=1000 e propriedades definidas no script. CE03-F: `python -u scripts/ce03_f.py`. CE03-E: `python -u scripts/ce03_e.py`, exige ESBMC 8.4.0 no PATH, /usr/bin/python3 e GNU time/timeout. Mypy 1.9.0 foi introduzido em E2 (`python -m pip install mypy==1.9.0`). Não confundir Z3 do sistema com solver interno. E3 depende dos modelos históricos de E2 e não é executável integralmente nesta cópia. Scripts CE04 dependem da árvore histórica completa. Os comandos não foram executados neste ambiente para validar reprodução integral. Resultados novos são gravados em resultados/ com timestamps.

## Evidências e lacunas

Os CSV/JSON e diagnósticos disponíveis incluem resultados e contraexemplos registrados. Não há garantia de armazenamento de cada entrada gerada pelo Hypothesis. Faltam os diretórios históricos completos com modelos, comandos e logs individuais, e os scripts CE03-C e CE03-E2 não estão disponíveis como arquivos independentes nesta cópia. Para completar, recuperar a árvore local original ou o ZIP CE04-DEF final. Não publicar antes de revisar dados privados, licenças e referências de caminhos. Não há licença atribuída automaticamente.

Resultados: 16/16 defeitos semeados detectados por Hypothesis e pelos modelos instrumentados (síntese histórica); 34/40 IDs com resultados conclusivos em propriedades instrumentadas. Não constitui prova integral dos programas nem ganho quantitativo sobre Hypothesis isolado.
