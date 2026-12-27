#!/usr/bin/env python3

import csv
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import time

from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path.cwd()

BASE = ROOT / "resultados" / \
    "CE03-E_20261208T194652380859Z"

TIMEOUT = 60

STAMP = datetime.now(timezone.utc).strftime(
    "%Y%m%dT%H%M%S%fZ"
)

DEST = ROOT / "resultados" / f"CE03-E2_{STAMP}"

os.umask(0o077)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def salvar_json(path, dados):
    path.write_text(
        json.dumps(
            dados,
            indent=2,
            ensure_ascii=False
        ) + "\n",
        encoding="utf-8"
    )


def classificar(rc, texto):
    if rc == 0 and "VERIFICATION SUCCESSFUL" in texto:
        return "SUCCESS"

    if rc == 1 and "VERIFICATION FAILED" in texto:
        return "FAIL"

    if rc == 124:
        return "TIMEOUT"

    if rc in (134, -6):
        return "SIGABRT"

    if rc in (139, -11):
        return "SIGSEGV"

    if rc in (137, -9):
        return "SIGKILL_CAUSA_INDETERMINADA"

    return "INCONCLUSIVO_TOOL_ERROR"


assert BASE.is_dir(), f"Campanha ausente: {BASE}"

for ferramenta in ("esbmc", "z3", "mypy", "timeout"):
    assert shutil.which(ferramenta), \
        f"Ferramenta ausente: {ferramenta}"

assert Path("/usr/bin/time").is_file()

historico = json.loads(
    (BASE / "resultados_ce03_e.json").read_text()
)

assert len(historico) == 26

pendentes = [
    r for r in historico
    if r["status"] != "SUCCESS"
]

assert len(pendentes) == 18

assert len({
    (r["id"], r["variante"])
    for r in pendentes
}) == 18

# Validar todos os modelos antes da campanha.
for registro in pendentes:
    origem = ROOT / registro["evidencias"] / "modelo.py"

    assert origem.is_file(), origem

    assert sha256(origem) == registro["sha256_modelo"], \
        f"Hash divergente: {origem}"

DEST.mkdir(parents=True, exist_ok=False)

shutil.copy2(
    Path(__file__),
    DEST / "script_executado.py"
)

shutil.copy2(
    BASE / "resultados_ce03_e.json",
    DEST / "resultados_anteriores.json"
)

shutil.copy2(
    BASE / "manifesto.csv",
    DEST / "manifesto.csv"
)

shutil.copy2(
    ROOT / "requirements_ce03_e2.txt",
    DEST / "requirements.txt"
)

with (DEST / "ambiente.txt").open("w") as arq:
    for comando in (
        ["uname", "-a"],
        ["python", "--version"],
        ["mypy", "--version"],
        ["esbmc", "--version"],
        ["z3", "--version"],
    ):
        arq.write("$ " + shlex.join(comando) + "\n")
        arq.flush()

        subprocess.run(
            comando,
            stdout=arq,
            stderr=subprocess.STDOUT,
            check=True
        )

resultados = []
diagnosticos = []

print("=" * 72)
print("CE03-E2 - REEXECUCAO COM MYPY DISPONIVEL")
print("=" * 72)
print("Campanha anterior:", BASE)
print("Nova campanha:", DEST)
print("Modelos pendentes:", len(pendentes))
print("Modelos preservados:", 26 - len(pendentes))
print("=" * 72, flush=True)

for indice, registro in enumerate(pendentes, 1):

    pid = registro["id"]
    variante = registro["variante"]

    pasta = DEST / pid / variante
    pasta.mkdir(parents=True)

    origem = ROOT / registro["evidencias"]

    modelo = pasta / "modelo.py"

    shutil.copy2(origem / "modelo.py", modelo)

    if (origem / "comando.txt").exists():
        shutil.copy2(
            origem / "comando.txt",
            pasta / "comando_anterior.txt"
        )

    assert sha256(modelo) == registro["sha256_modelo"]

    comando = [
        "/usr/bin/time",
        "-f",
        "real_s=%e\nuser_s=%U\nsys_s=%S\nrss_kib=%M",
        "-o",
        str(pasta / "recursos.txt"),
        "timeout",
        "-k", "5s",
        f"{TIMEOUT}s",
        "esbmc",
        "--python", "/usr/bin/python3",
        "--z3",
        "--function", "verificar",
        "--assign-param-nondet",
        str(modelo)
    ]

    (pasta / "comando.txt").write_text(
        shlex.join(comando) + "\n"
    )

    print(
        f"[{indice:02d}/18] {pid} {variante}",
        flush=True
    )

    inicio = time.monotonic()

    with (pasta / "stdout.log").open("wb") as out, \
         (pasta / "stderr.log").open("wb") as err:

        proc = subprocess.run(
            comando,
            stdout=out,
            stderr=err
        )

    duracao = time.monotonic() - inicio

    stdout = (pasta / "stdout.log").read_text(
        errors="replace"
    )

    stderr = (pasta / "stderr.log").read_text(
        errors="replace"
    )

    texto = stdout + "\n" + stderr

    status = classificar(proc.returncode, texto)

    recursos = {}

    for linha in (pasta / "recursos.txt").read_text().splitlines():
        if "=" in linha:
            chave, valor = linha.split("=", 1)
            recursos[chave] = valor.strip()

    vcc = re.search(
        r"Generated\s+(\d+)\s+VCC\(s\),\s+"
        r"(\d+)\s+remaining",
        texto
    )

    solver = re.search(
        r"Runtime decision procedure:\s*([\d.]+)s",
        texto
    )

    resultado = {
        "id": pid,
        "variante": variante,
        "arquivo": registro["arquivo"],
        "status_anterior": registro["status"],
        "status": status,
        "codigo_saida": proc.returncode,
        "duracao_s": round(duracao, 6),
        "real_s": recursos.get("real_s", ""),
        "user_s": recursos.get("user_s", ""),
        "sys_s": recursos.get("sys_s", ""),
        "rss_kib": recursos.get("rss_kib", ""),
        "vcc_geradas": int(vcc.group(1)) if vcc else None,
        "vcc_restantes": int(vcc.group(2)) if vcc else None,
        "solver_s": float(solver.group(1)) if solver else None,
        "mypy_ausente": "mypy not found" in texto.lower(),
        "dominio": registro["dominio"],
        "propriedade": registro["propriedade"],
        "sha256_base": registro["sha256_base"],
        "sha256_modelo": sha256(modelo),
        "evidencias": str(pasta.relative_to(ROOT))
    }

    salvar_json(pasta / "resultado.json", resultado)

    resultados.append(resultado)

    diagnosticos.append(
        "=" * 72 + "\n" +
        json.dumps(resultado, ensure_ascii=False) +
        "\n" + texto + "\n"
    )

    salvar_json(
        DEST / "resultados_parciais.json",
        resultados
    )

    print(
        f"    {registro['status']} -> {status}"
        f" | {duracao:.2f}s",
        flush=True
    )

salvar_json(
    DEST / "resultados_ce03_e2.json",
    resultados
)

with (DEST / "resultados_ce03_e2.csv").open(
    "w", newline="", encoding="utf-8"
) as arq:
    writer = csv.DictWriter(
        arq,
        fieldnames=list(resultados[0])
    )
    writer.writeheader()
    writer.writerows(resultados)

resumo = {
    "total": len(resultados),
    "por_status": dict(
        Counter(r["status"] for r in resultados)
    ),
    "transicoes": dict(
        Counter(
            r["status_anterior"] + " -> " + r["status"]
            for r in resultados
        )
    ),
    "novos_sucessos": sum(
        r["status"] == "SUCCESS"
        for r in resultados
    ),
    "avisos_mypy_ausente": sum(
        r["mypy_ausente"] for r in resultados
    ),
    "tempo_acumulado_s": round(
        sum(r["duracao_s"] for r in resultados), 6
    ),
    "timeout_s": TIMEOUT,
    "modelos_alterados": 0,
    "modelos_bem_sucedidos_reexecutados": 0
}

salvar_json(
    DEST / "resumo_ce03_e2.json",
    resumo
)

(DEST / "diagnosticos_ce03_e2.txt").write_text(
    "\n".join(diagnosticos),
    encoding="utf-8"
)

manifesto = DEST / "evidencias_sha256.txt"

arquivos = sorted(
    p for p in DEST.rglob("*")
    if p.is_file() and p != manifesto
)

with manifesto.open("w") as arq:
    for arquivo in arquivos:
        arq.write(
            f"{sha256(arquivo)}  "
            f"{arquivo.relative_to(DEST)}\n"
        )

print("=" * 72)
print(json.dumps(resumo, indent=2))
print("=" * 72)
print("RESULTADOS:", DEST)
print("CE03-E2 CONCLUIDA")
