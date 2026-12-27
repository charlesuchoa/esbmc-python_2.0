#!/usr/bin/env python3
"""CE05-C: frozen benchmark, sequential reproduction of CE03-C/D (no ESBMC)."""
from __future__ import annotations

import argparse
import ast
import collections
import csv
import datetime as dt
import hashlib
import importlib.metadata as md
import json
import os
from pathlib import Path
import platform
import re
import shlex
import shutil
import subprocess
import sys
import tarfile
import time

ROOT = Path(__file__).resolve().parent
COMMIT_REF = "627443ad57a5a8c967d7e0fe84c1926db0179451"
INPUTS = {
    "manifesto_fontes_congelado.csv": "0c3715a30bd08c0d74df2781ab7f7d4336fc25913cb82174fff007f085f2102d",
    "ce03_d_congelado.py": "a3a47b8c0730a2bed5fae6eca369df0435cac1651460bd2fed416b3ec227e516",
    "referencia_ce03_cd.csv": "652d60030514668b695dd7369646450575fafc3403471366ac5b80f7a4785d12",
    "referencia_dependencias.txt": "44fea2addcfe964dbcab80fbfb240b4e3c9bdc9039b62fe408cfc3be0ddca366",
}
VERSIONS = {"bandit": "1.9.4", "flake8": "7.5.0", "hypothesis": "6.170.34"}
TOOLS = ("python", "bandit", "flake8", "hypothesis")
LIMITS = {"python": 30, "bandit": 30, "flake8": 30, "hypothesis": 60}
TIME = Path("/usr/bin/time")
TIMEOUT = Path("/usr/bin/timeout")
ENV = dict(os.environ)
for key in ("PYTHONPATH", "PYTHONHOME", "PYTHONOPTIMIZE", "PYTHONSTARTUP"):
    ENV.pop(key, None)
ENV.update(PYTHONDONTWRITEBYTECODE="1", PYTHONNOUSERSITE="1",
           PYTHONHASHSEED="0", LC_ALL="C", LANG="C")
STATUS_OK = {"EXECUCAO_SEM_EXCECAO", "ERRO_EXECUCAO", "NO_FINDINGS",
             "FINDINGS", "PASS", "FAIL", "INCONCLUSIVO"}


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def now():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="microseconds")


def stamp():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")


def read_csv(path):
    with Path(path).open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def json_save(path, obj):
    p = Path(path)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(p)


def csv_save(path, rows):
    if not rows:
        return
    p = Path(path)
    tmp = p.with_name(p.name + ".tmp")
    with tmp.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    tmp.replace(p)


def key(row):
    return row["id"], row["variante"], row["ferramenta"]


def build_plan(manifest):
    require(len(manifest) == 40, "Manifesto precisa conter exatamente 40 programas.")
    require({r["id"] for r in manifest} == {f"{n:02d}" for n in range(1, 41)}, "IDs inesperados.")
    require(sum(r["classe_referencia"] == "defeito_semeado" for r in manifest) == 16, "Não são 16 defeitos semeados.")
    require(len({r["arquivo"] for r in manifest}) == 40, "Arquivos repetidos.")
    result = []
    for r in sorted(manifest, key=lambda x: x["id"]):
        require(Path(r["arquivo"]).name == r["arquivo"] and r["arquivo"].endswith(".py"), "Nome de fonte inválido.")
        seeded = r["classe_referencia"] == "defeito_semeado"
        same = r["sha256_original"] == r["sha256_lote_inicial"]
        require(seeded == (not same), f"Classe e hashes inconsistentes em {r['id']}.")
        variants = (("mutante", "lote_inicial", "sha256_lote_inicial"),
                    ("original_referencia", "originais", "sha256_original")) if seeded else (
                    ("sem_mutacao", "originais", "sha256_original"),)
        for v, folder, h in variants:
            for tool in TOOLS:
                result.append({"id": "P"+r["id"], "variante": v,
                               "arquivo": r["arquivo"], "fonte": f"{folder}/{r['arquivo']}",
                               "sha256": r[h], "classe_referencia": r["classe_referencia"],
                               "categoria_defeito": r["categoria_defeito"], "ferramenta": tool,
                               "limite_s": LIMITS[tool]})
    require(len(result) == 224 and len(set(map(key, result))) == 224, "Plano inconsistente.")
    return result


def check_sources(repo, manifest):
    """Check all 80 files and return exact hashes. Never modify the repository."""
    repo = Path(repo)
    mf = repo / "documentacao" / "manifesto.csv"
    require(mf.is_file() and digest(mf) == INPUTS["manifesto_fontes_congelado.csv"],
            f"Manifesto local diferente do congelado: {mf}. Não prossiga sem auditoria.")
    out = {}
    for r in manifest:
        for folder, h in (("originais", "sha256_original"), ("lote_inicial", "sha256_lote_inicial")):
            rel = f"{folder}/{r['arquivo']}"
            p = repo / rel
            require(p.is_file() and not p.is_symlink(), f"Fonte ausente ou link simbólico: {p}")
            actual = digest(p)
            require(actual == r[h], f"Hash divergente: {rel}\nesperado={r[h]}\nobtido={actual}")
            out[rel] = actual
    require(len(out) == 80, "Esperados 80 arquivos-base.")
    return out


def run_capture(argv, cwd=None):
    return subprocess.run([str(x) for x in argv], cwd=cwd, env=ENV, capture_output=True,
                          text=True, errors="replace", check=False, timeout=30)


def read_reference(plan):
    refs = read_csv(ROOT / "referencia_ce03_cd.csv")
    by_key = {key(x): x for x in refs}
    require(len(refs) == len(by_key) == len(plan) == 224, "Referência histórica incompleta.")
    for r in plan:
        old = by_key.get(key(r))
        require(old and old["sha256"] == r["sha256"] and old["arquivo"] == r["arquivo"],
                f"Histórico não corresponde ao plano: {key(r)}.")
    return by_key


def preflight(repo):
    for fname, expected in INPUTS.items():
        require(digest(ROOT / fname) == expected, f"Entrada entregue alterada: {fname}.")
    manifest = read_csv(ROOT / "manifesto_fontes_congelado.csv")
    plan = build_plan(manifest)
    hist = read_reference(plan)
    hashes = check_sources(repo, manifest)
    require(platform.system() == "Linux", "Use o Ubuntu do ambiente experimental.")
    require(platform.python_version() == "3.12.3",
            f"Python {platform.python_version()} diferente de 3.12.3.")
    require(sys.prefix != sys.base_prefix, "Ative a .venv histórica do benchmark.")
    versions = {"python": platform.python_version()}
    for package, expected in VERSIONS.items():
        try:
            actual = md.version(package)
        except md.PackageNotFoundError:
            raise RuntimeError(f"{package} não instalado no ambiente selecionado.") from None
        require(actual == expected, f"{package} {actual} diferente da versão histórica {expected}. Não atualize automaticamente.")
        versions[package] = actual
    for binary in (TIME, TIMEOUT):
        require(binary.is_file() and os.access(binary, os.X_OK), f"Executável necessário ausente: {binary}.")
    require(shutil.which("git") is not None, "git não encontrado.")
    g = run_capture(["git", "-C", repo, "rev-parse", "HEAD"])
    require(g.returncode == 0, f"Não foi possível identificar o commit local: {g.stderr}")
    git_status = run_capture(["git", "-C", repo, "status", "--porcelain", "--untracked-files=no"])
    require(git_status.returncode == 0, "git status falhou.")
    freeze = run_capture([sys.executable, "-m", "pip", "freeze"])
    require(freeze.returncode == 0, f"pip freeze falhou: {freeze.stderr}")
    old_deps = set((ROOT / "referencia_dependencias.txt").read_text().splitlines())
    deps = set(freeze.stdout.splitlines())
    info = {"campaign": "CE05-C", "commit_referencia": COMMIT_REF, "commit_local": g.stdout.strip(),
            "commit_igual_referencia": g.stdout.strip() == COMMIT_REF,
            "git_status_tracked": git_status.stdout, "repo": str(repo),
            "python_executable": sys.executable, "versions": versions,
            "platform": platform.platform(), "python_full": sys.version,
            "historical_requirements_missing": sorted(old_deps - deps),
            "extra_requirements": sorted(deps - old_deps),
            "planned_cases": 56, "planned_runs": 224, "source_hashes_verified": len(hashes),
            "frozen_worker_sha256": INPUTS["ce03_d_congelado.py"], "timeouts_s": LIMITS,
            "kill_after_s": 5, "hypothesis_seed": 20261208, "max_examples": 1000,
            "historical_reference_sha256": INPUTS["referencia_ce03_cd.csv"],
            "static_configuration": "Bandit JSON, arquivo isolado; Flake8 --isolated, formato default",
            "execution_directory": "snapshot independente; programas não alterados",
            "environment_overrides": {k: ENV[k] for k in ("PYTHONDONTWRITEBYTECODE","PYTHONNOUSERSITE","PYTHONHASHSEED","LC_ALL","LANG")}}
    return manifest, plan, hist, hashes, info, freeze.stdout


def classify(tool, rc, stdout, stderr, worker):
    """Raw outcome first; never treat infrastructure failure as defect detection."""
    result = {"status": "TOOL_ERROR", "quantidade_achados": None,
              "chamadas": None, "contraexemplo": None, "diagnostico": ""}
    if rc == 124:
        result.update(status="TIMEOUT", diagnostico="GNU timeout retornou 124.")
        return result
    if rc in (137, -9):
        result.update(status="SIGKILL_INCONCLUSIVO", diagnostico="Encerramento forçado; causa não inferida do exit code.")
        return result
    if rc < 0:
        result.update(diagnostico=f"Processo terminou por sinal {-rc}.")
        return result
    if tool == "python":
        if rc == 0:
            result["status"] = "EXECUCAO_SEM_EXCECAO"
        elif rc == 1 and "Traceback (most recent call last):" in stderr:
            result["status"] = "ERRO_EXECUCAO"
        else:
            result["diagnostico"] = f"Saída anormal do CPython: rc={rc}; revisar logs."
        return result
    if tool == "bandit":
        try:
            parsed = json.loads(stdout)
            findings, errors = parsed["results"], parsed["errors"]
            require(isinstance(findings, list) and isinstance(errors, list), "JSON inesperado do Bandit.")
            n = len(findings)
            result["quantidade_achados"] = n
            if errors:
                result["diagnostico"] = "Bandit registrou erros de análise; revisar JSON."
            elif (rc == 0 and n == 0) or (rc == 1 and n > 0):
                result["status"] = "FINDINGS" if n else "NO_FINDINGS"
            else:
                result["diagnostico"] = "Código de saída incompatível com achados."
        except (ValueError, KeyError, TypeError, RuntimeError) as exc:
            result["diagnostico"] = f"Saída Bandit inválida: {exc}"
        return result
    if tool == "flake8":
        lines = [s for s in stdout.splitlines() if s.strip()]
        # default format: path:line:col: CODE message
        parsed = [s for s in lines if re.match(r"^.+:\d+:\d+: [A-Z][0-9]+(?:\s|$)", s)]
        n = len(parsed)
        result["quantidade_achados"] = n
        if n != len(lines) or stderr.strip():
            result["diagnostico"] = "Saída extra do Flake8; revisar infraestrutura."
        elif (rc == 0 and n == 0) or (rc == 1 and n > 0):
            result["status"] = "FINDINGS" if n else "NO_FINDINGS"
        else:
            result["diagnostico"] = "Código de saída incompatível com achados."
        return result
    if tool == "hypothesis":
        statuses = {0:"PASS", 1:"FAIL", 2:"INCONCLUSIVO"}
        if isinstance(worker, dict):
            result["chamadas"] = worker.get("chamadas")
            result["contraexemplo"] = worker.get("contraexemplo")
            valid_count = type(result["chamadas"]) is int and result["chamadas"] >= 0
            valid_witness = (worker.get("status") != "FAIL" or isinstance(result["contraexemplo"], dict))
            if rc in statuses and worker.get("status") == statuses[rc] and valid_count and valid_witness:
                result["status"] = worker["status"]
            else:
                result["diagnostico"] = "JSON do executor inconsistente com o código de saída."
        else:
            result["diagnostico"] = "Executor congelado não produziu JSON válido."
        return result
    raise ValueError(tool)


def command(job, snapshot, worker_script, case_dir):
    src = snapshot / job["fonte"]
    tool = job["ferramenta"]
    if tool == "python":
        base = [sys.executable, str(src)]
    elif tool == "bandit":
        base = [sys.executable, "-m", "bandit", "-f", "json", str(src)]
    elif tool == "flake8":
        base = [sys.executable, "-m", "flake8", "--isolated", "--format=default", str(src)]
    elif tool == "hypothesis":
        base = [sys.executable, str(worker_script), "--worker", str(int(job["id"][1:])),
                str(src), str(case_dir / "worker.json")]
    else:
        raise ValueError(tool)
    return [str(TIME), "-f", "wall_s=%e\nuser_s=%U\nsystem_s=%S\nmax_rss_kib=%M", "-o",
            str(case_dir / "time.txt"), str(TIMEOUT), "--signal=TERM", "--kill-after=5s",
            f"{job['limite_s']}s", *base]


def read_metrics(path):
    data = {}
    if Path(path).is_file():
        for line in Path(path).read_text(errors="replace").splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                if k in {"wall_s","user_s","system_s","max_rss_kib"}:
                    try:
                        data[k] = int(v) if k == "max_rss_kib" else float(v)
                    except ValueError:
                        pass
    return {k: data.get(k) for k in ("wall_s", "user_s", "system_s", "max_rss_kib")}


def run_one(job, dest, snapshot, worker_script):
    case = dest / "jobs" / job["ferramenta"] / job["id"] / job["variante"]
    case.mkdir(parents=True)
    argv = command(job, snapshot, worker_script, case)
    json_save(case / "command.json", {"argv": argv, "cwd": str(snapshot), "timeout_s": job["limite_s"]})
    (case / "command.txt").write_text(shlex.join(argv) + "\n", encoding="utf-8")
    require(digest(snapshot / job["fonte"]) == job["sha256"], f"Fonte do caso mudou: {key(job)}")
    start_utc = now()
    start = time.perf_counter()
    with (case / "stdout.log").open("wb") as out, (case / "stderr.log").open("wb") as err:
        rc = subprocess.run(argv, cwd=snapshot, env=ENV, stdout=out, stderr=err, check=False).returncode
    duration = time.perf_counter() - start
    end_utc = now()
    stdout = (case / "stdout.log").read_text(errors="replace")
    stderr = (case / "stderr.log").read_text(errors="replace")
    try:
        w = json.loads((case / "worker.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        w = None
    res = {**job, "start_utc": start_utc, "end_utc": end_utc, "exit_code": rc,
           "controller_wall_s": round(duration, 6), **read_metrics(case / "time.txt"),
           **classify(job["ferramenta"], rc, stdout, stderr, w),
           "stdout_bytes": (case / "stdout.log").stat().st_size,
           "stderr_bytes": (case / "stderr.log").stat().st_size,
           "evidencia": str(case.relative_to(dest))}
    require(digest(snapshot / job["fonte"]) == job["sha256"], f"Fonte do caso alterada na execução: {key(job)}")
    require(digest(worker_script) == INPUTS["ce03_d_congelado.py"], "Executor congelado alterado.")
    json_save(case / "result.json", res)
    return res


def csv_results(path, rows):
    serialized = []
    for r in rows:
        copy = dict(r)
        if isinstance(copy.get("contraexemplo"), dict):
            copy["contraexemplo"] = json.dumps(copy["contraexemplo"], ensure_ascii=False, sort_keys=True)
        serialized.append(copy)
    csv_save(path, serialized)


def compare(rows, hist):
    out = []
    for r in rows:
        old = hist[key(r)]
        old_count = int(old["quantidade_achados"]) if old["quantidade_achados"] else None
        count_same = r["quantidade_achados"] == old_count
        same = old["status"] == r["status"]
        witness_same = None
        if r["ferramenta"] == "hypothesis" and r["status"] == old["status"] == "FAIL":
            try:
                prior = ast.literal_eval(old["contraexemplo"])
                witness_same = json.dumps(prior, sort_keys=True) == json.dumps(r["contraexemplo"], sort_keys=True)
            except (ValueError, SyntaxError, TypeError):
                pass
        out.append(dict(id=r["id"], variante=r["variante"], arquivo=r["arquivo"],
                        ferramenta=r["ferramenta"], sha256=r["sha256"],
                        status_historico=old["status"], status_ce05_c=r["status"],
                        status_igual=same, achados_historicos=old_count,
                        achados_ce05_c=r["quantidade_achados"], achados_iguais=count_same,
                        comparacao="IGUAL" if same and count_same else "DIVERGENTE_REVISAR",
                        chamadas_historicas=old["chamadas"], chamadas_ce05_c=r["chamadas"],
                        contraexemplo_igual=witness_same, duracao_historica_s=old["duracao_s"],
                        duracao_ce05_c_s=r["controller_wall_s"], rss_historico_kib=old["rss_kib"],
                        rss_ce05_c_kib=r["max_rss_kib"], evidencia=r["evidencia"]))
    return out


def summary(rows, comparison):
    def stats(tool):
        rs = [r for r in rows if r["ferramenta"] == tool]
        comp = [r for r in comparison if r["ferramenta"] == tool]
        walls = [r["wall_s"] for r in rs if r["wall_s"] is not None]
        rss = [r["max_rss_kib"] for r in rs if r["max_rss_kib"] is not None]
        return {"n": len(rs), "status": dict(collections.Counter(r["status"] for r in rs)),
                "by_variant": {v: dict(collections.Counter(r["status"] for r in rs if r["variante"] == v))
                               for v in ("mutante","original_referencia","sem_mutacao")},
                "findings": sum(r["quantidade_achados"] or 0 for r in rs) if tool in ("bandit","flake8") else None,
                "property_calls": sum(r["chamadas"] or 0 for r in rs) if tool == "hypothesis" else None,
                "wall_total_s": round(sum(walls), 6), "wall_measured_n": len(walls),
                "controller_wall_total_s": round(sum(r["controller_wall_s"] for r in rs), 6),
                "wall_max_s": max(walls, default=None), "max_rss_kib": max(rss, default=None),
                "rss_measured_n": len(rss),
                "historical_matches": sum(r["comparacao"] == "IGUAL" for r in comp),
                "historical_divergences": sum(r["comparacao"] != "IGUAL" for r in comp),
                "infrastructure_or_timeout_n": sum(r["status"] not in STATUS_OK for r in rs)}
    return {"completed_runs": len(rows), "complete": len(rows) == 224,
            "by_tool": {t: stats(t) for t in TOOLS},
            "historical_matches": sum(r["comparacao"] == "IGUAL" for r in comparison),
            "historical_divergences": sum(r["comparacao"] != "IGUAL" for r in comparison),
            "note": "IGUAL compara status e contagem de achados; chamadas, testemunhas e custos são informados separadamente."}


def hashes_write(dest):
    manifest = dest / "SHA256SUMS.txt"
    files = sorted(p for p in dest.rglob("*") if p.is_file() and p != manifest)
    manifest.write_text("".join(f"{digest(p)}  {p.relative_to(dest).as_posix()}\n" for p in files), encoding="utf-8")
    return len(files)


def make_archive(dest):
    archive = dest.parent / f"{dest.name}_evidencias.tar.gz"
    require(not archive.exists(), "Arquivo de saída já existe.")
    with tarfile.open(archive, "x:gz") as t:
        t.add(dest, arcname=dest.name)
    # Verify the bytes inside the new tar.gz against the manifest before delivery.
    expected = {}
    for line in (dest / "SHA256SUMS.txt").read_text(encoding="utf-8").splitlines():
        hsh, rel = line.split("  ", 1)
        expected[f"{dest.name}/{rel}"] = hsh
    expected[f"{dest.name}/SHA256SUMS.txt"] = digest(dest / "SHA256SUMS.txt")
    seen = set()
    with tarfile.open(archive, "r:gz") as t:
        for member in t:
            if member.isdir():
                continue
            require(member.isfile() and member.name in expected and member.name not in seen,
                    f"Membro inesperado no pacote de evidências: {member.name}")
            f = t.extractfile(member)
            require(f is not None, f"Membro sem conteúdo: {member.name}")
            with f:
                actual = hashlib.file_digest(f, "sha256").hexdigest()
            require(actual == expected[member.name], f"Hash divergente no pacote: {member.name}")
            seen.add(member.name)
    require(seen == set(expected), "Cobertura incompleta no pacote de evidências.")
    h = digest(archive)
    archive.with_name(archive.name + ".sha256").write_text(f"{h}  {archive.name}\n")
    return archive, h


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", type=Path, default=Path.home()/"mestrado"/"esbmc-python_2.0")
    ap.add_argument("--workspace", type=Path, default=Path.home()/"mestrado"/"benchmark_verificacao_python_v1")
    modes = ap.add_mutually_exclusive_group(required=True)
    modes.add_argument("--preflight", action="store_true", help="Somente validar entradas e ambiente.")
    modes.add_argument("--run", action="store_true", help="Executar os 224 casos e empacotar evidências.")
    args = ap.parse_args()
    repo, workspace = args.repo.resolve(), args.workspace.resolve()
    require(repo.is_dir(), f"Repositório não encontrado: {repo}")
    require(workspace.is_dir(), f"Workspace não encontrado: {workspace}")
    manifest, plan, hist, before, info, freeze = preflight(repo)
    print(json.dumps(info, indent=2, ensure_ascii=False), flush=True)
    if info["historical_requirements_missing"] or info["extra_requirements"]:
        print("AVISO: dependências diferem do freeze registrado; versões principais foram verificadas. Diferenças ficarão nos metadados.", flush=True)
    if not info["commit_igual_referencia"]:
        print("AVISO: HEAD diferente do commit de referência; 80 fontes e manifesto conferidos exatamente.", flush=True)
    print("PREFLIGHT PASS: 80 hashes, 56 casos, 224 execuções planejadas; nenhuma fonte modificada.", flush=True)
    if args.preflight:
        return 0
    # New directory, outside versioned benchmark repository.
    require(not workspace.is_relative_to(repo), "Use workspace separado do repositório Git.")
    dest = workspace / "resultados" / ("CE05-C_" + stamp())
    dest.mkdir(parents=True, exist_ok=False)
    print("DIRETORIO=" + str(dest), flush=True)
    info.update(start=now(), complete=False, output=str(dest))
    json_save(dest / "metadata.json", info)
    snapshot = dest / "snapshot"
    (snapshot / "documentacao").mkdir(parents=True)
    for rel in before:
        q = snapshot / rel
        q.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(repo / rel, q)
    shutil.copyfile(repo/"documentacao"/"manifesto.csv", snapshot/"documentacao"/"manifesto.csv")
    check_sources(snapshot, manifest)
    for fname in INPUTS:
        shutil.copyfile(ROOT / fname, dest / fname)
    shutil.copyfile(Path(__file__), dest / "runner.py")
    (dest / "pip_freeze.txt").write_text(freeze, encoding="utf-8")
    for name, argv in (("uname", ["uname", "-a"]), ("lscpu", ["lscpu"]), ("free", ["free", "-h"]),
                       ("gnu_time", [str(TIME), "--version"]), ("gnu_timeout", [str(TIMEOUT), "--version"])):
        if shutil.which(argv[0]):
            p = run_capture(argv)
            (dest / (name+".txt")).write_text(p.stdout + p.stderr, encoding="utf-8")
    csv_save(dest / "plano.csv", plan)
    json_save(dest / "source_hashes_before.json", before)
    rows = []
    error = None
    began = time.perf_counter()
    try:
        for job in plan:
            r = run_one(job, dest, snapshot, dest / "ce03_d_congelado.py")
            rows.append(r)
            print(f"[{len(rows):03d}/224] {r['ferramenta']:10} {r['id']} {r['variante']:20} {r['status']:25} {r['controller_wall_s']:.3f}s", flush=True)
            json_save(dest / "results.json", rows)
            csv_results(dest / "results.csv", rows)
    except (Exception, KeyboardInterrupt) as exc:
        error = repr(exc)
        print("EXECUÇÃO INTERROMPIDA: " + error, file=sys.stderr, flush=True)
    try:
        after = check_sources(repo, manifest)
        snap_after = check_sources(snapshot, manifest)
        integrity = after == before == snap_after
        json_save(dest / "source_hashes_after.json", {"repo": after, "snapshot": snap_after})
    except Exception as exc:
        integrity = False
        error = (error or "") + "; FALHA DE INTEGRIDADE: " + repr(exc)
    worker_ok = digest(dest / "ce03_d_congelado.py") == INPUTS["ce03_d_congelado.py"]
    comparison = compare(rows, hist)
    csv_save(dest / "comparacao_ce03_ce05_c.csv", comparison)
    csv_save(dest / "divergencias.csv", [r for r in comparison if r["comparacao"] != "IGUAL"])
    if not any(r["comparacao"] != "IGUAL" for r in comparison):
        (dest / "divergencias.txt").write_text("Nenhuma divergência de status ou número de achados nos registros concluídos.\n")
    report = summary(rows, comparison)
    report.update(duration_controller_s=round(time.perf_counter() - began, 6),
                  source_integrity_after=integrity, frozen_worker_integrity_after=worker_ok, error=error,
                  complete=len(rows) == 224 and integrity and worker_ok and error is None)
    json_save(dest / "summary.json", report)
    info.update(end=now(), completed_runs=len(rows), complete=report["complete"],
                source_integrity_after=integrity, frozen_worker_integrity_after=worker_ok, error=error)
    json_save(dest / "metadata.json", info)
    print(json.dumps(report, indent=2, ensure_ascii=False), flush=True)
    n = hashes_write(dest)
    archive, sha = make_archive(dest)
    print(f"MANIFESTO={n} arquivos verificados no pacote\nARQUIVO_FINAL={archive}\nSHA256={sha}", flush=True)
    return 0 if report["complete"] else 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, OSError, subprocess.SubprocessError) as exc:
        print("ERRO: " + str(exc), file=sys.stderr)
        sys.exit(2)
