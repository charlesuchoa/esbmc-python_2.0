#!/usr/bin/env python3
"""CE05-H1: reproducibility screening and bounded reduction, no GitHub writes."""
import argparse
import ast
import csv
import datetime as dt
import hashlib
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

HERE = Path(__file__).resolve().parent
BASE = Path.home() / "mestrado"
EXPECTED_ESBMC = "ff49af6b708bd0e5df3f6dd40f6db34f28dec3acee19812676e70414c934a0f1"
EXPECTED_COMMIT = "63cdd6b913795b65e345b9f20748b5d86f6302b7"
EXPECTED_MANIFEST = "0c3715a30bd08c0d74df2781ab7f7d4336fc25913cb82174fff007f085f2102d"
EXPECTED_REPO = "627443ad57a5a8c967d7e0fe84c1926db0179451"
CAP = 4294967296
REDUCIBLE = {"Z3_FP_SORTS", "CMATH_PHASE_POINTER_STRUCT", "FLOAT_TO_INT_PARAMETER",
             "ARITHMETIC_TYPE_LOST", "JSON_TYPE_ERROR_305", "JSON_CONVERSION",
             "SIGSEGV", "MATH_PI_MISSING"}
ENV = dict(os.environ, LC_ALL="C.UTF-8", TZ="UTC", PYTHONHASHSEED="0")
# No global change to OS, interpreter or repository.

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def write_json(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def csv_out(path, rows):
    keys = list(dict.fromkeys(k for row in rows for k in row))
    with Path(path).open("w", encoding="utf-8", newline="") as stream:
        if keys:
            w = csv.DictWriter(stream, fieldnames=keys)
            w.writeheader()
            w.writerows(rows)

def cmd_capture(argv, seconds=20):
    try:
        r = subprocess.run([str(x) for x in argv], capture_output=True, text=True,
                           errors="replace", timeout=seconds, env=ENV)
        return dict(argv=list(map(str, argv)), rc=r.returncode, stdout=r.stdout, stderr=r.stderr)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return dict(argv=list(map(str, argv)), rc=None, error=str(exc))

def check_package():
    for line in (HERE / "SHA256SUMS_executor.txt").read_text().splitlines():
        h, rel = line.split("  ", 1)
        if not (HERE / rel).is_file() or sha(HERE / rel) != h:
            raise RuntimeError(f"Integridade do executor: {rel}")
    if sha(HERE / "manifesto_fontes_congelado.csv") != EXPECTED_MANIFEST:
        raise RuntimeError("Manifesto congelado divergente.")

def repo_integrity(repo):
    records = list(csv.DictReader((HERE / "manifesto_fontes_congelado.csv").open()))
    errors = []
    for row in records:
        for folder, field in (("originais", "sha256_original"), ("lote_inicial", "sha256_lote_inicial")):
            p = repo / folder / row["arquivo"]
            if not p.is_file() or sha(p) != row[field]:
                errors.append(str(p))
    return {"expected": 2*len(records), "errors": errors}

def discover_historical(plan, roots):
    """Exact content match only; ignores large generated mutation trees and virtualenvs."""
    wanted = {x["sha256"] for x in plan if not x["source"]}
    found = {}
    scanned = 0
    skip_names = {".git", ".venv", "venv", "__pycache__", "node_modules", ".cache"}
    for root in roots:
        if not root.is_dir():
            continue
        for folder, dirs, files in os.walk(root, followlinks=False):
            dirs[:] = sorted(x for x in dirs if x not in skip_names and not x.startswith(
                ("CE05-F", "CE05-C", "CE05-G", "CE05-H", "ce05_h1_executor")))
            for filename in sorted(files):
                if not filename.endswith(".py"):
                    continue
                p = Path(folder) / filename
                try:
                    if p.is_symlink() or p.stat().st_size > 2_000_000:
                        continue
                    scanned += 1
                    h = sha(p)
                    if h in wanted and h not in found:
                        found[h] = str(p.resolve())
                except OSError:
                    continue
            if wanted <= found.keys():
                return found, scanned
    return found, scanned

def preflight(args, plan):
    check_package()
    if not args.repo.is_dir() or not args.workspace.is_dir():
        raise RuntimeError("Diretório do repositório ou workspace não existe.")
    for name in ("timeout", "prlimit", "git"):
        if shutil.which(name) is None:
            raise RuntimeError(f"Comando não encontrado: {name}")
    if not Path("/usr/bin/time").is_file() or not args.python.is_file():
        raise RuntimeError("GNU time ou Python do ESBMC não encontrado.")
    if not args.esbmc.is_file() or sha(args.esbmc) != EXPECTED_ESBMC:
        raise RuntimeError("Binário ESBMC 8.8.0 ausente ou SHA256 distinto do auditado.")
    vers = cmd_capture([args.esbmc, "--version"])
    git_hash = cmd_capture([args.esbmc, "--git-hash"])
    if "8.8.0" not in (vers.get("stdout","")+vers.get("stderr","")) or EXPECTED_COMMIT not in (
        git_hash.get("stdout","")+git_hash.get("stderr","")):
        raise RuntimeError("Versão/commit ESBMC diferente do ambiente auditado.")
    py = cmd_capture([args.python, "--version"])
    if "3.12.3" not in py.get("stdout","")+py.get("stderr",""):
        raise RuntimeError("Python do frontend diferente do histórico (3.12.3).")
    hashes = repo_integrity(args.repo)
    if hashes["errors"]:
        raise RuntimeError("Fontes congeladas divergentes: " + ", ".join(hashes["errors"][:8]))
    for case in plan:
        if case["source"] and sha(HERE / case["source"]) != case["sha256"]:
            raise RuntimeError("Snapshot divergente: " + case["case_id"])
    roots = [*args.model_dir, args.repo, args.workspace]
    found, scanned = discover_historical(plan, roots)
    historic = [x for x in plan if not x["source"]]
    metadata = {
        "campaign": "CE05-H1", "status": "PREFLIGHT_PASS",
        "esbmc": str(args.esbmc), "esbmc_sha256": sha(args.esbmc),
        "esbmc_version": vers, "esbmc_git_hash": git_hash,
        "python_frontend": py, "controller": sys.version, "platform": platform.platform(),
        "uname": cmd_capture(["uname", "-a"]), "memory": cmd_capture(["free", "-h"]),
        "repo": str(args.repo), "workspace": str(args.workspace),
        "repo_commit_expected": EXPECTED_REPO,
        "repo_head": cmd_capture(["git", "-C", args.repo, "rev-parse", "HEAD"]),
        "repo_status": cmd_capture(["git", "-C", args.repo, "status", "--porcelain"]),
        "source_integrity": hashes, "historical_models_found": sum(x["sha256"] in found for x in historic),
        "historical_models_total": len(historic), "historical_scan_roots": list(map(str, roots)),
        "historical_scanned_py": scanned, "historical_paths": found,
        "resource_limit_address_space_bytes": CAP, "full_timeout_s": args.full_timeout,
        "historic_timeout_s": args.historic_timeout, "probe_timeout_s": args.probe_timeout,
        "reduction_timeout_s": args.reduction_timeout, "reduction_attempts_per_family": args.max_reductions,
        "reduction_budget_per_family_s": args.reduction_budget,
        "historical_model_profile": "CE03-E/E2/E3 flags described in chapter 3; 4 GiB cap newly explicit; not a literal recreation of all historical environment settings",
    }
    print("PREFLIGHT PASS: 80 fontes conferidas; binário 8.8.0 e Python 3.12.3 conferidos.", flush=True)
    print(f"Modelos históricos localizados por SHA256: {metadata['historical_models_found']}/{len(historic)}.", flush=True)
    for x in historic:
        if x["sha256"] not in found:
            print(f"MODELO HISTÓRICO NÃO LOCALIZADO: {x['case_id']} ({x['historical_path']})", flush=True)
    return metadata, found

def classify(rc, log):
    # A resource error is not a reproduced frontend crash even if it returns SIGABRT.
    if rc == 124:
        return "TIMEOUT"
    if re.search(r"out_of_memory_error|out of memory|std::bad_alloc|cannot allocate memory", log, re.I):
        return "RESOURCE_MEMORY"
    if rc in (137, -9):
        return "SIGKILL_CAUSE_UNKNOWN"
    if re.search(r"type_error\.305", log, re.I):
        return "JSON_TYPE_ERROR_305"
    if (re.search(r"cmath\.py@F@phase@z", log, re.I) and
        re.search(r"type mismatch: got pointer, expected struct", log, re.I)):
        return "CMATH_PHASE_POINTER_STRUCT"
    if re.search(r"Z3 error[^\n]*(?:fp sorts expected|sort mismatch|sorts?[^\n]*expected|incompatible sorts?)", log, re.I):
        return "Z3_FP_SORTS"
    if "passing a float to an int parameter is not supported" in log:
        return "FLOAT_TO_INT_PARAMETER"
    if "Unsupported: arithmetic on a value whose type was lost" in log:
        return "ARITHMETIC_TYPE_LOST"
    for line in log.splitlines():
        if re.search(r"math(?:\.|@|::)pi", line, re.I) and re.search(
            r"error|not found|not declared|not defined|missing|could not|cannot|unknown|unable", line, re.I):
            return "MATH_PI_MISSING"
    if re.search(r"(?:nlohmann|\[json\.exception|json::(?:type_error|parse_error|out_of_range)|json[^\n]*(?:conversion error|exception))", log, re.I):
        return "JSON_CONVERSION"
    if rc in (139, -11):
        return "SIGSEGV"
    if rc in (134, -6):
        return "SIGABRT_OTHER"
    if re.search(r"VERIFICATION FAILED", log):
        if re.search(r"unwinding assertion", log, re.I):
            return "VERIFICATION_FAILED_UNWINDING_PRESENT"
        return "VERIFICATION_FAILED_REVIEW"
    if rc == 0 and "VERIFICATION SUCCESSFUL" in log:
        return "VERIFICATION_SUCCESSFUL"
    if "SMT solver failed" in log:
        return "SMT_SOLVER_ERROR_OTHER"
    return "OTHER_INCONCLUSIVE"

def diagnosis(result, case):
    if result["classification"] in ("TIMEOUT", "RESOURCE_MEMORY", "SIGKILL_CAUSE_UNKNOWN"):
        return "INCONCLUSIVO_RECURSOS"
    if case["target"] not in REDUCIBLE:
        return "REVISAR_DIAGNOSTICO_HISTORICO"
    if result["classification"] == case["target"]:
        hrc = case.get("historical_rc")
        # Probes have no historical exit code; actual baseline establishes one.
        if hrc is None or result["rc"] == hrc:
            return "ASSINATURA_REPRODUZIDA"
        return "ASSINATURA_MESMA_RETORNO_DIFERENTE"
    if result["classification"] in REDUCIBLE or result["classification"] == "SIGABRT_OTHER":
        return "OUTRO_DIAGNOSTICO"
    return "ASSINATURA_NAO_OBSERVADA_NESTA_EXECUCAO"

def command(args, case, source):
    base = [str(args.esbmc)]
    if case["profile"] == "historical_model":
        base += ["--python", str(args.python), "--z3", "--function", "verificar",
                 "--assign-param-nondet", str(source)]
    elif case["profile"] == "probe_model":
        base += ["--python", str(args.python), "--z3", "--floatbv", "--unwind", "20",
                 "--color", "never", "--function", "verificar", "--assign-param-nondet", str(source)]
    else:
        base += [str(source), "--python", str(args.python), "--z3", "--floatbv",
                 "--unwind", "20", "--color", "never"]
    return base

def run_esbmc(args, case, source, dest, limit):
    dest.mkdir(parents=True, exist_ok=False)
    raw = command(args, case, source)
    wrapped = ["/usr/bin/time", "-v", "-o", str(dest / "time.txt"),
               "timeout", "--signal=TERM", "--kill-after=5s", str(limit)+"s",
               "prlimit", f"--as={CAP}", "--", *raw]
    (dest/"command.txt").write_text(shlex.join(wrapped)+"\n")
    start = time.monotonic()
    with (dest/"stdout.log").open("wb") as stdout, (dest/"stderr.log").open("wb") as stderr:
        try:
            ret = subprocess.run(wrapped, stdout=stdout, stderr=stderr, cwd=dest,
                                 env=ENV, timeout=limit+20)
            rc = ret.returncode
        except subprocess.TimeoutExpired:
            rc = 124
        except OSError as exc:
            stderr.write(str(exc).encode())
            rc = None
    log = "\n".join((dest / f).read_text(errors="replace") for f in ("stdout.log", "stderr.log"))
    selected = [line[:600] for line in log.splitlines() if re.search(
        r"error|exception|unsupported|segmentation|abort|sort mismatch|verification (?:failed|successful)|signal", line, re.I)]
    result = {"case_id": case["case_id"], "source_sha256": sha(source), "source": str(source),
              "rc": rc, "classification": classify(rc, log), "duration_s": round(time.monotonic()-start, 3),
              "limit_s": limit, "command": raw, "diagnostic_lines": selected[-25:]}
    result["comparison"] = diagnosis(result, case)
    write_json(dest/"result.json", result)
    return result

def smoke(args, case, src, dest):
    """One concrete smoke execution only; not equivalence or exhaustive testing."""
    dest.mkdir(parents=True, exist_ok=True)
    try:
        compile(src.read_bytes(), str(src), "exec")
    except (SyntaxError, ValueError) as exc:
        res = {"status": "INVALID_SYNTAX", "error": str(exc)}
        write_json(dest/"smoke.json", res)
        return res
    if case["profile"] != "full":
        if case.get("sample") is None:
            res = {"status":"NO_CONCRETE_SAMPLE"}
            write_json(dest/"smoke.json", res)
            return res
        harness = "import runpy,sys; ns=runpy.run_path(sys.argv[1]); ns['verificar'](float(sys.argv[2]))"
        argv = [str(args.python), "-B", "-c", harness, str(src), repr(case["sample"])]
    else:
        argv = [str(args.python), "-B", str(src)]
    result = cmd_capture(["timeout", "--kill-after=2s", "10s", "prlimit", f"--as={CAP}", "--", *argv], seconds=15)
    res = {"status": "PASS" if result["rc"] == 0 else "FAIL_OR_INCONCLUSIVE", **result,
           "scope": "one concrete execution; does not establish semantic equivalence"}
    write_json(dest/"smoke.json", res)
    return res

def deletion_candidates(source):
    """Try removing whole statement ranges without introducing new computation.
    Never delete a statement subtree containing an assert or the verificar entry."""
    tree = ast.parse(source)
    lines = source.splitlines(keepends=True)
    spans = set()
    for node in ast.walk(tree):
        if not isinstance(node, ast.stmt):
            continue
        if isinstance(node, (ast.Return, ast.Import, ast.ImportFrom, ast.Assert)):
            continue
        if any(isinstance(x, ast.Assert) or
               (isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) and x.name == "verificar")
               for x in ast.walk(node)):
            continue
        start, end = node.lineno - 1, node.end_lineno
        # Avoid cutting decorators, same-line statements or semicolon-separated commands.
        if getattr(node, "decorator_list", []):
            continue
        if lines[start][:node.col_offset].strip() or lines[end-1][node.end_col_offset:].strip():
            continue
        spans.add((start,end))
    for start,end in sorted(spans, key=lambda p:(-(p[1]-p[0]), p[0])):
        candidate = "".join(lines[:start]+lines[end:])
        try:
            compile(candidate, "<candidate>", "exec")
        except (SyntaxError, ValueError):
            continue
        if candidate.strip():
            yield candidate, [start+1, end]

def reduce_case(args, case, baseline, source, dest):
    dest.mkdir(parents=True, exist_ok=False)
    base_text = source.read_text(encoding="utf-8")
    best = base_text
    count = 0
    accepted = []
    attempts = []
    started = time.monotonic()
    sig, rc = baseline["classification"], baseline["rc"]
    seen = set()
    while count < args.max_reductions and time.monotonic()-started < args.reduction_budget:
        changed = False
        for trial, removed in deletion_candidates(best):
            if count >= args.max_reductions or time.monotonic()-started >= args.reduction_budget:
                break
            key = hashlib.sha256(trial.encode()).hexdigest()
            if key in seen:
                continue
            seen.add(key)
            count += 1
            work = dest / f"attempt_{count:02d}"
            work.mkdir()
            candidate = work/"candidate.py"
            candidate.write_text(trial)
            sm = smoke(args, case, candidate, work)
            row = {"trial":count, "removed_lines_current_source":removed, "sha256":sha(candidate),
                   "smoke":sm["status"], "accepted":False}
            if sm["status"] == "PASS":
                r = run_esbmc(args, case, candidate, work/"esbmc", args.reduction_timeout)
                row.update({"classification":r["classification"], "rc":r["rc"]})
                if r["classification"] == sig and r["rc"] == rc:
                    row["accepted"] = True
                    best = trial
                    accepted.append(count)
                    changed = True
            attempts.append(row)
            write_json(dest/"attempts.json", attempts)
            if changed:
                break
        if not changed:
            break
    best_path = dest/"candidate.py"
    best_path.write_text(best)
    sm = smoke(args, case, best_path, dest/"final_smoke")
    repetitions = [run_esbmc(args, case, best_path, dest/f"confirmation_{i}", args.reduction_timeout)
                   for i in (1,2)]
    stable = sm["status"] == "PASS" and all(r["classification"] == sig and r["rc"] == rc for r in repetitions)
    result = {"case_id":case["case_id"],"signature":sig,"rc":rc,
              "source_sha256":sha(source),"candidate_sha256":sha(best_path),
              "original_bytes":len(base_text.encode()),"candidate_bytes":len(best.encode()),
              "original_lines":len(base_text.splitlines()),"candidate_lines":len(best.splitlines()),
              "attempts":count,"accepted":accepted,"confirmed_twice":stable,
              "label":("CANDIDATO_REDUZIDO_CONFIRMADO" if accepted else "CANDIDATO_BASE_CONFIRMADO") if stable else "CANDIDATO_NAO_CONFIRMADO",
              "scope":"Bounded statement deletion; not proof of minimality or semantic preservation."}
    write_json(dest/"reduction.json", result)
    return result

def archive_output(root):
    files = sorted(p for p in root.rglob("*") if p.is_file() and p.name != "SHA256SUMS.txt")
    lines = [f"{sha(p)}  {p.relative_to(root).as_posix()}" for p in files]
    (root/"SHA256SUMS.txt").write_text("\n".join(lines)+"\n")
    archive = root.with_name(root.name+"_evidencias.tar.gz")
    with tarfile.open(archive,"w:gz") as tar:
        tar.add(root,arcname=root.name)
    with tarfile.open(archive,"r:gz") as tar:
        for line in lines:
            h, rel = line.split("  ",1)
            f=tar.extractfile(root.name+"/"+rel)
            if f is None or hashlib.sha256(f.read()).hexdigest()!=h:
                raise RuntimeError("Arquivo final inconsistente: "+rel)
    digest = sha(archive)
    archive.with_suffix(archive.suffix+".sha256").write_text(f"{digest}  {archive.name}\n")
    print(f"SHA256={digest}\nARQUIVO_FINAL={archive}",flush=True)

def run(args, plan, metadata, historical):
    tag = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    root = (args.workspace/"resultados"/f"CE05-H1_{tag}").resolve()
    root.mkdir(parents=True, exist_ok=False)
    for fn in ("ce05_h1.py","plan.json","triagem_recursos.json","manifesto_fontes_congelado.csv",
               "SHA256SUMS_executor.txt","LEIA-ME_CE05-H1.txt","diagnosticos_CE05_D_selecionados.txt"):
        shutil.copy2(HERE/fn, root/fn)
    shutil.copytree(HERE, root/"executor", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    write_json(root/"metadata.json", metadata)
    write_json(root/"esbmc_help.json",cmd_capture([args.esbmc,"--help"]))
    write_json(root/"esbmc_solvers.json",cmd_capture([args.esbmc,"--list-solvers"]))
    if args.esbmc84:
        write_json(root/"esbmc84_optional.json",{
            "path":str(args.esbmc84),"sha256":sha(args.esbmc84),
            "version":cmd_capture([args.esbmc84,"--version"]),
            "help":cmd_capture([args.esbmc84,"--help"]),
            "note":"Optional historical help only; no 8.4 run."})
    records=[]; reductions=[]; resolved=[]
    write_json(root/"reductions.json", reductions)
    # Freeze all located inputs before starting measurements.
    for case in plan:
        d = root/"cases"/case["case_id"]; d.mkdir(parents=True)
        original = (HERE/case["source"]) if case["source"] else historical.get(case["sha256"])
        if original is not None:
            src = d/"source"/"case.py"; src.parent.mkdir()
            shutil.copy2(original,src)
            if sha(src)!=case["sha256"]:
                raise RuntimeError("Snapshot mismatch: "+case["case_id"])
        else:
            src=None
        write_json(d/"input.json",{"case":case, "located_path":str(original) if original else None})
        resolved.append((case,src,d))
    incomplete = False
    try:
        for i,(case,src,d) in enumerate(resolved,1):
            print(f"[{i}/{len(plan)}] {case['case_id']} | {case['target']}",flush=True)
            row = {"case_id":case["case_id"],"origin":case["origin"],"profile":case["profile"],
                   "target":case["target"],"expected_sha256":case["sha256"],
                   "historical_status":case.get("historical_status"),"historical_rc":case.get("historical_rc")}
            if src is None:
                row.update({"comparison":"MODELO_HISTORICO_NAO_LOCALIZADO","classification":"NOT_RUN","rc":None})
            else:
                sm=smoke(args,case,src,d/"cpython")
                limit=(args.probe_timeout if case["origin"]=="HIPOTESE_NOVA" else
                       args.historic_timeout if case["profile"]=="historical_model" else args.full_timeout)
                result=run_esbmc(args,case,src,d/"baseline",limit)
                row.update({k:result[k] for k in ("classification","comparison","rc","duration_s","limit_s")})
                row["cpython_smoke"]=sm["status"]
            records.append(row)
            write_json(root/"results.json",records); csv_out(root/"results.csv",records)
            print("    "+row["comparison"]+" | "+row["classification"],flush=True)
        if args.max_reductions:
            # One representative per signature by default. Prefer a historical/full baseline over a probe.
            for sig in sorted(REDUCIBLE):
                indexes = [i for i,r in enumerate(records) if r["target"]==sig and
                           r.get("comparison")=="ASSINATURA_REPRODUZIDA" and r.get("cpython_smoke")=="PASS"]
                if not indexes:
                    continue
                i = indexes[0]; case,src,d=resolved[i]
                baseline=json.loads((d/"baseline"/"result.json").read_text())
                print(f"REDUÇÃO {sig}: {case['case_id']}",flush=True)
                reduced=reduce_case(args,case,baseline,src,root/"reductions"/sig)
                reductions.append(reduced)
                write_json(root/"reductions.json",reductions); csv_out(root/"reductions.csv",reductions)
    except KeyboardInterrupt:
        incomplete=True
        print("Interrompido pelo usuário; empacotando evidências parciais.",flush=True)
    checks=repo_integrity(args.repo)
    snapshots_ok=all(src is None or sha(src)==c["sha256"] for c,src,d in resolved)
    from collections import Counter
    summary={"campaign":"CE05-H1","planned":len(plan),"recorded":len(records),
             "not_run_missing":sum(r["classification"]=="NOT_RUN" for r in records),
             "executed":sum(r["classification"]!="NOT_RUN" for r in records),
             "comparison_counts":dict(Counter(r["comparison"] for r in records)),
             "classification_counts":dict(Counter(r["classification"] for r in records)),
             "reductions":reductions,"repo_integrity_after":checks,"snapshots_intact":snapshots_ok,
             "esbmc_integrity_after":sha(args.esbmc)==EXPECTED_ESBMC,
             "complete_execution":not incomplete and len(records)==len(plan),
             "scope":"Technical triage only. No issue published; no minimality proof; missing models are not negative results."}
    write_json(root/"summary.json", summary)
    archive_output(root)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True)
    g.add_argument("--preflight",action="store_true");g.add_argument("--run",action="store_true")
    p.add_argument("--repo", type=Path, default=BASE/"esbmc-python_2.0")
    p.add_argument("--workspace", type=Path, default=BASE/"benchmark_verificacao_python_v1")
    p.add_argument("--esbmc",type=Path,default=BASE/"ferramentas/esbmc-8.8/release/release/bin/esbmc")
    p.add_argument("--python",type=Path,default=Path("/usr/bin/python3"))
    p.add_argument("--esbmc84",type=Path,help="Opcional: ajuda e versão do executável antigo")
    p.add_argument("--model-dir",type=Path,action="append",default=[],help="Diretório adicional para localizar modelos antigos por hash")
    p.add_argument("--full-timeout",type=int,default=900)
    p.add_argument("--historic-timeout",type=int,default=60)
    p.add_argument("--probe-timeout",type=int,default=90)
    p.add_argument("--reduction-timeout",type=int,default=60)
    p.add_argument("--max-reductions",type=int,default=8)
    p.add_argument("--reduction-budget",type=int,default=180)
    args=p.parse_args()
    for key in ("repo","workspace","esbmc","python"):
        setattr(args,key,getattr(args,key).expanduser().resolve())
    if args.esbmc84:
        args.esbmc84=args.esbmc84.expanduser().resolve()
        if not args.esbmc84.is_file():
            p.error("--esbmc84 inexistente")
    args.model_dir=[x.expanduser().resolve() for x in args.model_dir]
    if any(getattr(args,k)<=0 for k in ("full_timeout","historic_timeout","probe_timeout","reduction_timeout","reduction_budget")) or args.max_reductions<0:
        p.error("limites invalidos")
    plan=json.loads((HERE/"plan.json").read_text())
    try:
        metadata,historical=preflight(args,plan)
        if args.run:
            run(args,plan,metadata,historical)
    except (OSError,RuntimeError,ValueError) as exc:
        print("ERRO CE05-H1: "+str(exc),file=sys.stderr)
        return 2
    return 0

if __name__=="__main__":
    raise SystemExit(main())
