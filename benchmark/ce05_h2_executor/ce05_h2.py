#!/usr/bin/env python3
"""CE05-H2 manual minimization, differential controls, confirmation; no GitHub writes."""
import argparse
import datetime as dt
import json
from pathlib import Path
import shutil
import sys
import copy
import re
from collections import Counter
import h1_common as h

HERE=Path(__file__).resolve().parent

def preflight(args, plan):
    h.check_package()
    if not args.repo.is_dir() or not args.workspace.is_dir():
        raise RuntimeError("Repositório ou workspace não localizado.")
    for tool in ("timeout","prlimit","git"):
        if not shutil.which(tool):
            raise RuntimeError("Comando ausente: "+tool)
    if not Path("/usr/bin/time").is_file() or not args.python.is_file():
        raise RuntimeError("GNU time ou Python ausente.")
    if not args.esbmc.is_file() or h.sha(args.esbmc)!=h.EXPECTED_ESBMC:
        raise RuntimeError("Hash ESBMC divergente da CE05-H1.")
    version=h.cmd_capture([args.esbmc,"--version"])
    commit=h.cmd_capture([args.esbmc,"--git-hash"])
    python=h.cmd_capture([args.python,"--version"])
    if "8.8.0" not in version.get("stdout","")+version.get("stderr","") or h.EXPECTED_COMMIT not in commit.get("stdout","")+commit.get("stderr",""):
        raise RuntimeError("Versão/commit ESBMC divergente.")
    if python.get("stdout","").strip()!="Python 3.12.3":
        raise RuntimeError("Python frontend divergente de 3.12.3.")
    integrity=h.repo_integrity(args.repo)
    if integrity["errors"]:
        raise RuntimeError("Fontes congeladas divergentes: "+str(integrity["errors"][:8]))
    for c in plan:
        if h.sha(HERE/c["source"])!=c["sha256"]:
            raise RuntimeError("Hash divergente: "+c["case_id"])
    meta={"campaign":"CE05-H2","h1_archive_sha256":"bfd891c1a3e782621e6066e125e1e3163f4c8fe35bf043905376657a28c98b5d",
          "esbmc_sha256":h.sha(args.esbmc),"version":version,"git_hash":commit,"python":python,
          "source_integrity":integrity,"repo_head":h.cmd_capture(["git","-C",args.repo,"rev-parse","HEAD"]),
          "repo_status":h.cmd_capture(["git","-C",args.repo,"status","--porcelain"]),
          "uname":h.cmd_capture(["uname","-a"]),"memory":h.cmd_capture(["free","-h"]),
          "rlimit_as":h.CAP,"screen_timeout_s":args.timeout,"historical_retest_timeout_s":args.retest_timeout,
          "confirmation_repetitions":2}
    if args.esbmc89:
        if args.esbmc89==args.esbmc or not args.esbmc89.is_file():
            raise RuntimeError("Forneça um binário 8.9 separado da 8.8.")
        v89=h.cmd_capture([args.esbmc89,"--version"])
        c89=h.cmd_capture([args.esbmc89,"--git-hash"])
        if not re.search(r"ESBMC version 8\.9(?:\.\d+)?\b",v89.get("stdout","")+v89.get("stderr","")) or "90b1b58d16839b5de7a3698b1e9a14a6840c7a8c" not in c89.get("stdout","")+c89.get("stderr",""):
            raise RuntimeError("Binário 8.9 não corresponde ao commit da release oficial v8.9.")
        meta["release_89"]={"path":str(args.esbmc89),"sha256":h.sha(args.esbmc89),"version":v89,"git_hash":c89,
                            "reference":"https://github.com/esbmc/esbmc/releases/tag/v8.9"}
    else:
        meta["release_89"]={"status":"NOT_PROVIDED"}
        print("ATENÇÃO: versão 8.9 não fornecida; comparativo atual ficará pendente.",flush=True)
    print(f"PREFLIGHT PASS | 80/80 fontes | {len(plan)} entradas | ESBMC 8.8.0 / Python 3.12.3",flush=True)
    return meta

def inspect(c, result, log):
    # The distinct Z3 FP and rounding-mode messages cannot be conflated.
    same=(result["classification"]==c["target"] and
          result["rc"]==c["expected_rc"] and
          (c["required_fragment"] is None or c["required_fragment"] in log))
    if result["classification"] in ("TIMEOUT","RESOURCE_MEMORY","SIGKILL_CAUSE_UNKNOWN"):
        return "INCONCLUSIVO_RECURSOS"
    if c["role"]=="control":
        if same:
            return "CONTROLE_REPRODUZ_DIAGNOSTICO"
        if result["classification"]=="VERIFICATION_SUCCESSFUL":
            return "CONTROLE_SUCESSO"
        return "CONTROLE_OUTRO_RESULTADO"
    return "ASSINATURA_EXATA" if same else "ASSINATURA_NAO_REPRODUZIDA"

def measure(args,c,src,dest,limit):
    sm=h.smoke(args,c,src,dest/"cpython")
    result=h.run_esbmc(args,c,src,dest/"esbmc",limit)
    logs="\n".join((dest/"esbmc"/n).read_text(errors="replace") for n in ("stdout.log","stderr.log"))
    status=inspect(c,result,logs)
    row={k:c[k] for k in ("case_id","family","role","profile","target","expected_rc","required_fragment","sha256","parent")}
    row.update({"classification":result["classification"],"rc":result["rc"],"duration_s":result["duration_s"],
                "smoke":sm["status"],"status":status,"lines":len(src.read_text().splitlines()),
                "bytes":src.stat().st_size,"limit_s":limit})
    h.write_json(dest/"assessment.json",row)
    return row

def run(args,plan,meta):
    tag=dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    root=(args.workspace/"resultados"/f"CE05-H2_{tag}").resolve()
    root.mkdir(parents=True)
    shutil.copytree(HERE,root/"executor",ignore=shutil.ignore_patterns("__pycache__","*.pyc"))
    h.write_json(root/"metadata.json",meta)
    h.write_json(root/"esbmc_help.json",h.cmd_capture([args.esbmc,"--help"]))
    h.write_json(root/"esbmc_solvers.json",h.cmd_capture([args.esbmc,"--list-solvers"]))
    if args.esbmc84:
        h.write_json(root/"esbmc84_optional.json",{
            "sha256":h.sha(args.esbmc84),"version":h.cmd_capture([args.esbmc84,"--version"]),
            "help":h.cmd_capture([args.esbmc84,"--help"])})
    cases={c["case_id"]:c for c in plan}
    sources={}
    for c in plan:
        d=root/"cases"/c["case_id"];d.mkdir(parents=True)
        src=d/"case.py";shutil.copy2(HERE/c["source"],src)
        if h.sha(src)!=c["sha256"]:
            raise RuntimeError("Snapshot inválido: "+c["case_id"])
        sources[c["case_id"]]=src
        h.write_json(d/"input.json",c)
    rows=[]; finals=[]; compare89=[]; interrupted=False
    h.write_json(root/"confirmations.json",finals)
    try:
        for i,c in enumerate(plan,1):
            id=c["case_id"]
            limit=args.retest_timeout if c["role"]=="historical_retest" else args.timeout
            print(f"[{i}/{len(plan)}] {id} | {c['family']} | {c['role']}",flush=True)
            row=measure(args,c,sources[id],sources[id].parent/"screen",limit)
            rows.append(row)
            h.write_json(root/"results.json",rows);h.csv_out(root/"results.csv",rows)
            print("    "+row["status"]+" | "+row["classification"],flush=True)
        for family in sorted({c["family"] for c in plan}):
            eligible=[r for r in rows if r["family"]==family and r["role"]!="control" and
                      r["status"]=="ASSINATURA_EXATA" and r["smoke"]=="PASS"]
            if not eligible:
                finals.append({"family":family,"status":"SEM_CANDIDATO_REPRODUZIDO"})
            else:
                # shortest tested candidate; not global minimality
                r=min(eligible,key=lambda r:(r["bytes"],r["lines"],r["case_id"]))
                c=cases[r["case_id"]];src=sources[r["case_id"]]
                d=root/"confirmations"/family;d.mkdir(parents=True)
                candidate=d/"reproducer.py";shutil.copy2(src,candidate)
                print(f"CONFIRMAÇÃO {family}: {r['case_id']} | {r['lines']} linhas",flush=True)
                limit=args.retest_timeout if c["role"]=="historical_retest" else args.timeout
                reps=[measure(args,c,candidate,d/f"repeat_{i}",limit) for i in (1,2)]
                stable=all(x["status"]=="ASSINATURA_EXATA" and x["smoke"]=="PASS" for x in reps)
                finals.append({"family":family,"case_id":r["case_id"],"lines":r["lines"],"bytes":r["bytes"],
                               "sha256":h.sha(candidate),"status":"CONFIRMADO_2_REPETICOES" if stable else "NAO_CONFIRMADO",
                               "role":r["role"],"profile":r["profile"],"exact_fragment":c["required_fragment"],
                               "controls":[{"case_id":x["case_id"],"status":x["status"],"classification":x["classification"]} for x in rows if x["family"]==family and x["role"]=="control"],
                               "scope":"Shortest confirmed tested candidate; manual review required; not global minimality."})
            h.write_json(root/"confirmations.json",finals); h.csv_out(root/"confirmations.csv",finals)
        if args.esbmc89:
            # Same source, options, budget, concrete sample; independent binary and solver build.
            a89=copy.copy(args);a89.esbmc=args.esbmc89
            h.write_json(root/"esbmc89_help.json",h.cmd_capture([args.esbmc89,"--help"]))
            h.write_json(root/"esbmc89_solvers.json",h.cmd_capture([args.esbmc89,"--list-solvers"]))
            chosen={x["case_id"] for x in finals if x.get("status")=="CONFIRMADO_2_REPETICOES"}
            selected=[c for c in plan if c["role"] in ("anchor","historical_retest") or c["case_id"] in chosen]
            for i,c in enumerate(selected,1):
                id=c["case_id"];src=sources[id]
                limit=args.retest_timeout if c["role"]=="historical_retest" else args.timeout
                print(f"[8.9 {i}/{len(selected)}] {id}",flush=True)
                d=root/"comparison_89"/id
                first=measure(a89,c,src,d/"screen",limit)
                old=next(x for x in rows if x["case_id"]==id)
                entry={"case_id":id,"family":c["family"],"sha256":c["sha256"],
                       "status_88":old["status"],"classification_88":old["classification"],
                       "rc_88":old["rc"],"status_89":first["status"],"classification_89":first["classification"],
                       "rc_89":first["rc"],"smoke_89":first["smoke"],"repeat_89":None,
                       "same_signature_confirmed_89":False}
                if first["status"]=="ASSINATURA_EXATA" and first["smoke"]=="PASS":
                    again=measure(a89,c,src,d/"repeat",limit)
                    entry["repeat_89"]=again["status"]
                    entry["same_signature_confirmed_89"]=again["status"]=="ASSINATURA_EXATA" and again["smoke"]=="PASS"
                compare89.append(entry)
                h.write_json(root/"comparison_89.json",compare89);h.csv_out(root/"comparison_89.csv",compare89)
    except KeyboardInterrupt:
        interrupted=True
        print("Interrompido; preservando evidências parciais.",flush=True)
    summary={"campaign":"CE05-H2","planned":len(plan),"recorded":len(rows),
             "complete":not interrupted and len(rows)==len(plan) and len(finals)==len({x["family"] for x in plan}),
             "status_counts":dict(Counter(r["status"] for r in rows)),
             "classification_counts":dict(Counter(r["classification"] for r in rows)),
             "confirmations":finals,"comparison_89":compare89,
             "release_89_supplied":bool(args.esbmc89),
             "release_89_integrity_after":h.sha(args.esbmc89)==meta["release_89"]["sha256"] if args.esbmc89 else None,
             "repo_integrity_after":h.repo_integrity(args.repo),
             "snapshot_integrity_after":all(h.sha(sources[c["case_id"]])==c["sha256"] for c in plan),
             "esbmc_integrity_after":h.sha(args.esbmc)==h.EXPECTED_ESBMC,
             "scope":"No GitHub issue published. Historical retests are bounded with explicit unwind 20; absence of signature is not proof of a fix."}
    h.write_json(root/"summary.json",summary)
    h.archive_output(root)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    mode=p.add_mutually_exclusive_group(required=True)
    mode.add_argument("--preflight",action="store_true")
    mode.add_argument("--run",action="store_true")
    p.add_argument("--repo",type=Path,default=h.BASE/"esbmc-python_2.0")
    p.add_argument("--workspace",type=Path,default=h.BASE/"benchmark_verificacao_python_v1")
    p.add_argument("--esbmc",type=Path,default=h.BASE/"ferramentas/esbmc-8.8/release/release/bin/esbmc")
    p.add_argument("--python",type=Path,default=Path("/usr/bin/python3"))
    p.add_argument("--esbmc84",type=Path)
    p.add_argument("--esbmc89",type=Path,help="Binário separado da release oficial v8.9 (recomendado)")
    p.add_argument("--timeout",type=int,default=60)
    p.add_argument("--retest-timeout",type=int,default=120)
    args=p.parse_args()
    for k in ("repo","workspace","esbmc","python","esbmc84","esbmc89"):
        if getattr(args,k) is not None:
            setattr(args,k,getattr(args,k).expanduser().resolve())
    if args.timeout<=0 or args.retest_timeout<=0 or (args.esbmc84 and not args.esbmc84.is_file()):
        p.error("Limite inválido ou binário histórico ausente.")
    plan=json.loads((HERE/"plan.json").read_text())
    try:
        meta=preflight(args,plan)
        if args.run:
            run(args,plan,meta)
    except (OSError,ValueError,RuntimeError) as exc:
        print(f"ERRO CE05-H2: {exc}",file=sys.stderr)
        return 2
    return 0

if __name__=="__main__":
    raise SystemExit(main())
