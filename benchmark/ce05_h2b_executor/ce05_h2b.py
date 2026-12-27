#!/usr/bin/env python3
"""CE05-H2b — focused 8.9 confirmation of changed exit codes and controls."""
import argparse
import copy
import datetime
import json
from pathlib import Path
import shutil
import sys
import h1_common as h

HERE=Path(__file__).resolve().parent
SHA89="6207f6462ba081245d54c539dbf1b428da430edd8b88c8f090328c2822912594"
COMMIT89="90b1b58d16839b5de7a3698b1e9a14a6840c7a8c"

def preflight(a,plan):
    h.check_package()
    for p in (a.repo,a.workspace,a.python,a.esbmc,a.esbmc89):
        if not p.exists(): raise RuntimeError(f"Caminho não localizado: {p}")
    for tool in ("git","timeout","prlimit"):
        if not shutil.which(tool): raise RuntimeError(f"Falta {tool}")
    if not Path("/usr/bin/time").is_file():raise RuntimeError("GNU time não localizado")
    if h.sha(a.esbmc)!=h.EXPECTED_ESBMC or h.sha(a.esbmc89)!=SHA89:
        raise RuntimeError("Binário diferente da versão congelada CE05-H2")
    versions={}
    for label,p,commit in (("8.8",a.esbmc,h.EXPECTED_COMMIT),("8.9",a.esbmc89,COMMIT89)):
        v=h.cmd_capture([p,"--version"]);g=h.cmd_capture([p,"--git-hash"])
        if f"{label}.0" not in v.get("stdout","")+v.get("stderr","") or commit not in g.get("stdout","")+g.get("stderr",""):
            raise RuntimeError("Versão ou commit divergente: "+label)
        versions[label]={"path":str(p),"sha256":h.sha(p),"version":v,"git_hash":g}
    py=h.cmd_capture([a.python,"--version"])
    if py.get("stdout","").strip()!="Python 3.12.3":raise RuntimeError("Python diferente de 3.12.3")
    integ=h.repo_integrity(a.repo)
    if integ["errors"]:raise RuntimeError("Fontes congeladas alteradas")
    for c in plan:
        if h.sha(HERE/c["source"])!=c["sha256"]:raise RuntimeError("Hash inválido: "+c["case_id"])
    print(f"PREFLIGHT PASS | {len(plan)} entradas | 80/80 fontes | 8.8 e 8.9 conferidas",flush=True)
    return {"campaign":"CE05-H2b","parent_sha256":"02e85b5d36b4f93a6fe61a329e2dba1f4f54dd831fb0a6635319e287d513cdfc",
        "versions":versions,"python":py,"source_integrity":integ,"rlimit_as":h.CAP,
        "repo_head":h.cmd_capture(["git","-C",a.repo,"rev-parse","HEAD"]),"uname":h.cmd_capture(["uname","-a"]),
        "timeout_s":a.timeout,"historical_retest_timeout_s":120}

def measure(a,c,src,d,release,rep):
    d.mkdir(parents=True); sm=h.smoke(a,c,src,d/"cpython")
    r=h.run_esbmc(a,c,src,d/"esbmc",120 if c["case_id"]=="H01" else a.timeout)
    logs="\n".join((d/"esbmc"/f).read_text(errors="replace") for f in ("stdout.log","stderr.log"))
    if r["classification"] in ("TIMEOUT","RESOURCE_MEMORY","SIGKILL_CAUSE_UNKNOWN"):
        status="INCONCLUSIVO_RECURSOS"
    elif c["role"]=="control":
        status="CONTROLE_SUCESSO" if r["classification"]=="VERIFICATION_SUCCESSFUL" and r["rc"]==0 else "CONTROLE_OUTRO"
    else:
        status="ASSINATURA_EXATA" if (r["classification"]==c["target"] and r["rc"]==c["expected_rc"] and
               c["required_fragment"] in logs) else "ASSINATURA_NAO_REPRODUZIDA"
    row={"case_id":c["case_id"],"family":c["family"],"role":c["role"],"release":release,"repeat":rep,
         "rc":r["rc"],"expected_rc":c["expected_rc"],"classification":r["classification"],
         "status":status,"smoke":sm["status"],"sha256":h.sha(src),"bytes":src.stat().st_size,
         "lines":len(src.read_text().splitlines()),"duration_s":r["duration_s"]}
    h.write_json(d/"assessment.json",row); print(c["case_id"],release,rep,status,flush=True)
    return row

def run(a,plan,meta):
    tag=datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    root=(a.workspace/"resultados"/f"CE05-H2b_{tag}").resolve()
    root.mkdir(parents=True)
    shutil.copytree(HERE,root/"executor",ignore=shutil.ignore_patterns("__pycache__","*.pyc"))
    h.write_json(root/"metadata.json",meta)
    a89=copy.copy(a);a89.esbmc=a.esbmc89
    rows=[]; sources={}
    for c in plan:
        d=root/"cases"/c["case_id"];d.mkdir(parents=True)
        src=d/"case.py";shutil.copy2(HERE/c["source"],src);sources[c["case_id"]]=src
        h.write_json(d/"input.json",c)
    def save():h.write_json(root/"results.json",rows);h.csv_out(root/"results.csv",rows)
    incomplete=False; selected=None
    try:
        for c in plan:
            src=sources[c["case_id"]]
            for rep in range(1,c["repetitions"]+1):
                rows.append(measure(a89,c,src,src.parent/"8.9"/f"screen_{rep}",'8.9',rep));save()
        candidates=[r for r in rows if r["role"]=="reduce_Z00" and r["status"]=="ASSINATURA_EXATA" and r["smoke"]=="PASS"]
        if candidates:
            selected=min(candidates,key=lambda r:(r["bytes"],r["lines"],r["case_id"]))["case_id"]
            c=next(x for x in plan if x["case_id"]==selected);src=sources[selected]
            for ver,args in (("8.8",a),("8.9",a89)):
                for rep in (1,2):
                    rows.append(measure(args,c,src,src.parent/ver/f"confirm_{rep}",ver,rep+1));save()
    except KeyboardInterrupt:
        incomplete=True
        print("Execução interrompida; preservando resultados parciais.",flush=True)
    h.write_json(root/"summary.json",{"campaign":"CE05-H2b","complete":not incomplete,
      "planned_screen_measurements":sum(c["repetitions"] for c in plan),"records":len(rows),
      "selected_Z00_candidate":selected,"repo_integrity_after":h.repo_integrity(a.repo),
      "snapshots_intact":all(h.sha(sources[c["case_id"]])==c["sha256"] for c in plan),
      "esbmc88_intact":h.sha(a.esbmc)==h.EXPECTED_ESBMC,"esbmc89_intact":h.sha(a.esbmc89)==SHA89,
      "scope":"Confirmation of observed new exit codes; 8.9 controls; exploratory new complex sort and shorter Z00 candidates. No publication."})
    h.archive_output(root)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    g=p.add_mutually_exclusive_group(required=True);g.add_argument("--preflight",action="store_true");g.add_argument("--run",action="store_true")
    p.add_argument("--repo",type=Path,default=h.BASE/"esbmc-python_2.0")
    p.add_argument("--workspace",type=Path,default=h.BASE/"benchmark_verificacao_python_v1")
    p.add_argument("--python",type=Path,default=Path("/usr/bin/python3"))
    p.add_argument("--esbmc",type=Path,default=h.BASE/"ferramentas/esbmc-8.8/release/release/bin/esbmc")
    p.add_argument("--esbmc89",type=Path,default=h.BASE/"ferramentas/esbmc-8.9/release/release/bin/esbmc")
    p.add_argument("--timeout",type=int,default=60)
    a=p.parse_args()
    for k in ("repo","workspace","python","esbmc","esbmc89"):setattr(a,k,getattr(a,k).expanduser().resolve())
    if a.timeout<=0:p.error("Timeout inválido")
    try:
        plan=json.loads((HERE/"plan.json").read_text());meta=preflight(a,plan)
        if a.run:run(a,plan,meta)
    except (OSError,RuntimeError,ValueError) as e:
        print("ERRO CE05-H2b:",e,file=sys.stderr);return 2
    return 0
if __name__=="__main__":raise SystemExit(main())
