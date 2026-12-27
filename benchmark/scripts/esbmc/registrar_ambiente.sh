#!/usr/bin/env bash

set -u

BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
SAIDA="$BASE/documentacao/protocolos/ambiente_esbmc.txt"

{
    echo "=============================================="
    echo "AMBIENTE EXPERIMENTAL - ESBMC"
    echo "=============================================="

    echo
    echo "Data UTC:"
    date -u '+%Y-%m-%dT%H:%M:%SZ'

    echo
    echo "Sistema operacional:"
    cat /etc/os-release

    echo
    echo "Kernel:"
    uname -a

    echo
    echo "Processador:"
    lscpu

    echo
    echo "Memoria:"
    free -h

    echo
    echo "Python:"
    /usr/bin/python3 --version

    echo
    echo "ESBMC:"
    /usr/bin/esbmc --version

    echo
    echo "Solucionadores:"
    /usr/bin/esbmc --list-solvers

    echo
    echo "Z3 instalado no sistema:"
    if command -v z3 >/dev/null 2>&1; then
        z3 --version
    else
        echo "Executavel z3 nao encontrado no PATH"
    fi

    echo
    echo "Mypy:"
    if command -v mypy >/dev/null 2>&1; then
        mypy --version
    else
        echo "Mypy nao instalado no PATH"
    fi

    echo
    echo "Caminho do benchmark:"
    echo "$BASE"

    echo
    echo "SHA-256 dos arquivos originais:"
    (
        cd "$BASE"
        find originais -maxdepth 1 -type f -name '*.py' \
          -print0 | sort -z | xargs -0 -r sha256sum
    )

    echo
    echo "SHA-256 dos arquivos do lote inicial:"
    (
        cd "$BASE"
        find lote_inicial -maxdepth 1 -type f -name '*.py' \
          -print0 | sort -z | xargs -0 -r sha256sum
    )

    echo
    echo "=============================================="
    echo "FIM DO REGISTRO"
    echo "=============================================="

} > "$SAIDA" 2>&1

STATUS=$?

echo "Arquivo gerado: $SAIDA"
echo "Codigo de saida: $STATUS"

exit "$STATUS"
