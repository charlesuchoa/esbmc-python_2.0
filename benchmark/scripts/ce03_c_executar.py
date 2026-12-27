import csv
import hashlib
import json
import os
import platform
import shlex
import subprocess
import sys
import time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

STAMP = datetime.now(timezone.utc).strftime(
    "%Y%m%dT%H%M%S%fZ"
)

DEST = ROOT / "resultados" / f"CE03-C_{STAMP}"
DEST.mkdir(parents=True, exist_ok=False)

PYTHON = sys.executable
TIME = "/usr/bin/time"

TIMEOUT = 30

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def salvar_json(path, dados):
    path.write_text(
        json.dumps(
            dados,
            indent=2,
            ensure_ascii=False
        ),
        encoding="utf-8"
    )


def executar(comando, pasta):

    pasta.mkdir(parents=True, exist_ok=True)

    stdout = pasta / "stdout.txt"
    stderr = pasta / "stderr.txt"
    recursos = pasta / "recursos.txt"

    cmd = [
        TIME,
        "-f",
        "real_s=%e\nuser_s=%U\nsys_s=%S\nrss_kib=%M",
        "-o",
        str(recursos),
        "timeout",
        "--kill-after=5s",
        f"{TIMEOUT}s",
        *comando
    ]

    (pasta / "comando.txt").write_text(
        shlex.join(cmd) + "\n",
        encoding="utf-8"
    )

    inicio_utc = datetime.now(timezone.utc).isoformat()
    inicio = time.perf_counter()

    with stdout.open("wb") as out, stderr.open("wb") as err:

        processo = subprocess.run(
            cmd,
            stdout=out,
            stderr=err,
            cwd=ROOT,
            check=False
        )

    duracao = time.perf_counter() - inicio

    metricas = {}

    if recursos.exists():

        for linha in recursos.read_text(
            errors="replace"
        ).splitlines():

            if "=" in linha:
                chave, valor = linha.split("=", 1)
                metricas[chave] = valor

    return {
        "inicio_utc": inicio_utc,
        "codigo_saida": processo.returncode,
        "duracao_s": round(duracao, 6),
        "cpu_usuario_s": metricas.get("user_s", ""),
        "cpu_sistema_s": metricas.get("sys_s", ""),
        "rss_kib": metricas.get("rss_kib", ""),
        "stdout_bytes": stdout.stat().st_size,
        "stderr_bytes": stderr.stat().st_size
    }


def classificar(ferramenta, pasta, codigo):

    if codigo == 124:
        return "TIMEOUT", ""

    if codigo in (137, -9):
        return "SIGKILL_CAUSA_INDETERMINADA", ""

    if codigo in (126, 127):
        return "TOOL_ERROR", ""

    if codigo < 0 or codigo >= 128:
        return "TOOL_ERROR", ""

    if ferramenta == "python":

        if codigo == 0:
            return "EXECUCAO_SEM_EXCECAO", ""

        return "ERRO_EXECUCAO", ""

    if ferramenta == "bandit":

        try:

            dados = json.loads(
                (pasta / "stdout.txt").read_text(
                    encoding="utf-8"
                )
            )

            quantidade = len(dados["results"])

            if dados.get("errors"):
                return "TOOL_ERROR", quantidade

            if codigo == 0 and quantidade == 0:
                return "NO_FINDINGS", 0

            if codigo == 1 and quantidade > 0:
                return "FINDINGS", quantidade

            return "TOOL_ERROR", quantidade

        except (ValueError, KeyError, TypeError):
            return "TOOL_ERROR", ""

    if ferramenta == "flake8":

        texto = (pasta / "stdout.txt").read_text(
            encoding="utf-8",
            errors="replace"
        )

        erros = [
            linha for linha in texto.splitlines()
            if linha.strip()
        ]

        stderr = (pasta / "stderr.txt").read_text(
            errors="replace"
        )

        if codigo == 0 and not erros:
            return "NO_FINDINGS", 0

        if codigo == 1 and erros and not stderr.strip():
            return "FINDINGS", len(erros)

        return "TOOL_ERROR", ""

    return "INDETERMINADO", ""


with (ROOT / "documentacao" / "manifesto.csv").open(
    encoding="utf-8-sig",
    newline=""
) as arquivo:

    manifesto = list(csv.DictReader(arquivo))

assert len(manifesto) == 40

assert sum(
    r["classe_referencia"] == "defeito_semeado"
    for r in manifesto
) == 16

assert sum(
    r["classe_referencia"] == "sem_mutacao"
    for r in manifesto
) == 24

# Validar os 80 arquivos antes de executar.

for registro in manifesto:

    nome = registro["arquivo"]

    original = ROOT / "originais" / nome
    lote = ROOT / "lote_inicial" / nome

    assert sha256(original) == registro["sha256_original"]
    assert sha256(lote) == registro["sha256_lote_inicial"]

    if registro["classe_referencia"] == "sem_mutacao":
        assert sha256(original) == sha256(lote)

print("INTEGRIDADE DOS 80 ARQUIVOS: OK", flush=True)

casos = []

for registro in manifesto:

    nome = registro["arquivo"]

    if registro["classe_referencia"] == "defeito_semeado":

        casos.append((
            registro,
            "mutante",
            ROOT / "lote_inicial" / nome
        ))

        casos.append((
            registro,
            "original_referencia",
            ROOT / "originais" / nome
        ))

    else:

        casos.append((
            registro,
            "sem_mutacao",
            ROOT / "originais" / nome
        ))

assert len(casos) == 56

ferramentas = {
    "python": lambda p: [
        PYTHON, str(p)
    ],
    "bandit": lambda p: [
        PYTHON, "-m", "bandit",
        "-f", "json", str(p)
    ],
    "flake8": lambda p: [
        PYTHON, "-m", "flake8",
        "--isolated", str(p)
    ]
}

resultados = []

total = len(casos) * len(ferramentas)

for registro, variante, programa in casos:

    for ferramenta, montar_comando in ferramentas.items():

        identificador = f"P{int(registro['id']):02d}"

        pasta = (
            DEST
            / ferramenta
            / identificador
            / variante
        )

        hash_antes = sha256(programa)

        metricas = executar(
            montar_comando(programa),
            pasta
        )

        hash_depois = sha256(programa)

        assert hash_antes == hash_depois

        status, quantidade = classificar(
            ferramenta,
            pasta,
            metricas["codigo_saida"]
        )

        resultado = {
            "id": identificador,
            "programa": registro["arquivo"],
            "variante": variante,
            "classe_referencia": registro["classe_referencia"],
            "categoria_defeito": registro["categoria_defeito"],
            "ferramenta": ferramenta,
            "status": status,
            "quantidade_achados": quantidade,
            "sha256_programa": hash_antes,
            **metricas,
            "diretorio_evidencias": str(
                pasta.relative_to(ROOT)
            )
        }

        salvar_json(
            pasta / "resultado.json",
            resultado
        )

        resultados.append(resultado)

        print(
            f"[{len(resultados):03d}/{total}] "
            f"{identificador} "
            f"{variante:20s} "
            f"{ferramenta:8s} "
            f"{status:25s} "
            f"{metricas['duracao_s']:.3f}s",
            flush=True
        )

        # Atualizar o CSV a cada execução.

        with (DEST / "resultados_ce03_c.csv").open(
            "w",
            encoding="utf-8",
            newline=""
        ) as arquivo:

            writer = csv.DictWriter(
                arquivo,
                fieldnames=list(resultados[0])
            )

            writer.writeheader()
            writer.writerows(resultados)


resumo = {
    "campanha": "CE03-C",
    "python": sys.version,
    "plataforma": platform.platform(),
    "programas_distintos": len(casos),
    "execucoes_previstas": total,
    "execucoes_realizadas": len(resultados),
    "timeout_s": TIMEOUT,
    "resultados_por_ferramenta": {
        ferramenta: dict(
            Counter(
                r["status"]
                for r in resultados
                if r["ferramenta"] == ferramenta
            )
        )
        for ferramenta in ferramentas
    },
    "resultados_por_variante": {
        ferramenta: {
            variante: dict(
                Counter(
                    r["status"]
                    for r in resultados
                    if r["ferramenta"] == ferramenta
                    and r["variante"] == variante
                )
            )
            for variante in [
                "mutante",
                "original_referencia",
                "sem_mutacao"
            ]
        }
        for ferramenta in ferramentas
    },
    "programas_base_modificados": False
}

salvar_json(
    DEST / "resumo_ce03_c.json",
    resumo
)

# Consolidar os diagnósticos para análise posterior.

with (DEST / "diagnosticos_ce03_c.txt").open(
    "w",
    encoding="utf-8"
) as relatorio:

    for resultado in resultados:

        if resultado["status"] in (
            "NO_FINDINGS",
            "EXECUCAO_SEM_EXCECAO"
        ):
            continue

        pasta = ROOT / resultado["diretorio_evidencias"]

        relatorio.write("=" * 80 + "\n")

        relatorio.write(
            json.dumps(
                resultado,
                ensure_ascii=False,
                indent=2
            )
        )

        for nome in ("stdout.txt", "stderr.txt"):

            relatorio.write(f"\n\n--- {nome} ---\n")

            relatorio.write(
                (pasta / nome).read_text(
                    encoding="utf-8",
                    errors="replace"
                )
            )

        relatorio.write("\n\n")

# Conferir novamente todos os arquivos base.

for registro in manifesto:

    nome = registro["arquivo"]

    assert sha256(
        ROOT / "originais" / nome
    ) == registro["sha256_original"]

    assert sha256(
        ROOT / "lote_inicial" / nome
    ) == registro["sha256_lote_inicial"]

# Preservar o script e o ambiente utilizados.

(DEST / "script_executado.py").write_bytes(
    Path(__file__).read_bytes()
)

(DEST / "manifesto.csv").write_bytes(
    (ROOT / "documentacao" / "manifesto.csv").read_bytes()
)

with (DEST / "requirements.txt").open("w") as arquivo:

    subprocess.run(
        [PYTHON, "-m", "pip", "freeze"],
        stdout=arquivo,
        check=True
    )

arquivos = sorted(
    p for p in DEST.rglob("*")
    if p.is_file()
)

with (DEST / "evidencias_sha256.txt").open(
    "w",
    encoding="utf-8"
) as arquivo:

    for p in arquivos:

        arquivo.write(
            f"{sha256(p)}  {p.relative_to(DEST)}\n"
        )

print()
print(json.dumps(resumo, indent=2, ensure_ascii=False))
print()
print(f"DIRETORIO_FINAL={DEST}")
print("CE03-C: CONCLUIDA")

