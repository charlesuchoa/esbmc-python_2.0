#!/usr/bin/env python3
"""CE05-F0: audit frozen properties, run baseline and initialize Cosmic Ray work orders.
Does not execute mutations or modify historical sources.
"""
import argparse, csv, hashlib, io, json, os, shlex, subprocess, sys, tarfile
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter

COMMIT="627443ad57a5a8c967d7e0fe84c1926db0179451"
SOURCE_MANIFEST="0c3715a30bd08c0d74df2781ab7f7d4336fc25913cb82174fff007f085f2102d"
E_ARCHIVE="422be479877ce03490107f096faaaaea5d514b08afb841ad15ff3b82e1d5d731"
FREEZE_ARCHIVE="aa3e6a96adf19ecdd7d1ab79ecde834f65b9207f45450d7936036c10a9372d58"
FREEZE_MANIFEST="ae223ff48449950e1a4989429f7b598187f57e57f66e3bef336c692446128137"
PROPERTY_SHA="a3a47b8c0730a2bed5fae6eca369df0435cac1651460bd2fed416b3ec227e516"
def sha(b): return hashlib.sha256(b).hexdigest()
def need(ok,msg):
    if not ok: raise RuntimeError(msg)
def save(p,obj): p.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
def utc(): return datetime.now(timezone.utc).isoformat()
def tarread(blob,strip=False):
    out={}
    with tarfile.open(fileobj=io.BytesIO(blob),mode="r:gz") as t:
        for m in t:
            if not m.isfile(): continue
            n=m.name
            if strip: n=n.split("/",1)[1]
            need(n not in out,"Duplicate tar member "+n)
            out[n]=t.extractfile(m).read()
    return out
def manifest(blob):
    out={}
    for line in blob.decode().splitlines():
        h,n=line.split(maxsplit=1); n=n.lstrip("*")
        need(n not in out,"Duplicate manifest entry "+n)
        out[n]=h
    return out
def audit(data,entries):
    for n,h in entries.items(): need(n in data and sha(data[n])==h,"Hash mismatch "+n)
def git(repo,*args):
    return subprocess.check_output(["git","-C",str(repo),*args],text=True).strip()
def run(cmd,cwd,stem,env,timeout=None):
    (cwd/(stem+".command.txt")).write_text("cd "+shlex.quote(str(cwd))+"\n"+shlex.join(cmd)+"\n")
    with (cwd/(stem+".stdout.log")).open("wb") as o,(cwd/(stem+".stderr.log")).open("wb") as e:
        try: rc=subprocess.run(cmd,cwd=cwd,env=env,stdout=o,stderr=e,timeout=timeout).returncode
        except subprocess.TimeoutExpired: rc=124
    return rc
def main():
    h=Path.home()/ "mestrado"
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo",type=Path,default=h/"esbmc-python_2.0")
    ap.add_argument("--archive",type=Path,default=h/"CE05-E_evidencias.tar.gz")
    ap.add_argument("--cosmic-ray",type=Path,default=h/"ferramentas/cosmic-ray-venv/bin/cosmic-ray")
    ap.add_argument("--output",type=Path,default=h/"benchmark_verificacao_python_v1/resultados")
    a=ap.parse_args()
    repo=a.repo.resolve(); cr=a.cosmic_ray.absolute()
    need(sys.version_info[:3]==(3,12,3),"Use benchmark Python 3.12.3")
    import hypothesis
    need(hypothesis.__version__=="6.170.34","Hypothesis version differs from historical environment")
    need(cr.is_file(),"Cosmic Ray not found: "+str(cr))
    need(git(repo,"rev-parse","HEAD")==COMMIT,"Unexpected commit")
    need(not git(repo,"status","--porcelain"),"Git working tree is not clean")
    blob=a.archive.read_bytes(); need(sha(blob)==E_ARCHIVE,"CE05-E archive hash mismatch")
    outer=tarread(blob,True); om=manifest(outer["SHA256SUMS.txt"])
    need(len(om)==265,"Unexpected CE05-E manifest size"); audit(outer,om)
    fb=outer["propriedades_congeladas.tar.gz"]; fm=outer["SHA256SUMS_congelamento.txt"]
    need(sha(fb)==FREEZE_ARCHIVE and sha(fm)==FREEZE_MANIFEST,"Freeze hash mismatch")
    frozen=tarread(fb); entries=manifest(fm)
    need(len(entries)==108,"Unexpected freeze manifest size"); audit(frozen,entries)
    prop=frozen["scripts/ce03_d.py"]; need(sha(prop)==PROPERTY_SHA,"Frozen property hash mismatch")
    mb=(repo/"documentacao/manifesto.csv").read_bytes()
    need(sha(mb)==SOURCE_MANIFEST,"Source manifest hash mismatch")
    rows=list(csv.DictReader(io.StringIO(mb.decode("utf-8-sig"))))
    need(len(rows)==40 and sorted(int(r["id"]) for r in rows)==list(range(1,41)),"Expected 40 unique IDs")
    def audit_sources():
        for r in rows:
            name=r["arquivo"]; need(Path(name).name==name,"Invalid filename")
            for folder,key in (("originais","sha256_original"),("lote_inicial","sha256_lote_inicial")):
                need(sha((repo/folder/name).read_bytes())==r[key],"Source hash mismatch "+folder+"/"+name)
    audit_sources()
    dest=a.output.resolve()/("CE05-F0_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))
    dest.mkdir(parents=True)
    (dest/"runner.py").write_bytes(Path(__file__).read_bytes())
    (dest/"manifesto_fontes.csv").write_bytes(mb)
    (dest/"SHA256SUMS_congelamento.txt").write_bytes(fm)
    (dest/"ce03_d_congelado.py").write_bytes(prop)
    env=dict(os.environ,LC_ALL="C",LANG="C",PYTHONDONTWRITEBYTECODE="1",PYTHONHASHSEED="0")
    env.pop("PYTHONOPTIMIZE",None)
    metadata={"campaign":"CE05-F0","start":utc(),"commit":COMMIT,"python":sys.version,
              "hypothesis":hypothesis.__version__,"property_sha256":PROPERTY_SHA,
              "freeze_archive_sha256":FREEZE_ARCHIVE,"archive_sha256":E_ARCHIVE,
              "sources_verified":80,"frozen_verified":108,"baseline_timeout_s":60,
              "cosmic_ray":str(cr),"planned_programs":40,"complete":False}
    save(dest/"metadata.json",metadata)
    for cmd,stem in [([str(cr),"--version"],"cosmic_ray_version"),([str(cr),"--help"],"cosmic_ray_help"),
                     ([str(cr),"apply","--help"],"cosmic_ray_apply_help"),([str(cr),"dump","--help"],"cosmic_ray_dump_help"),
                     ([str(cr),"operators"],"cosmic_ray_operators"),
                     ([sys.executable,"-m","pip","freeze"],"benchmark_requirements"),
                     ([str(cr.parent/"python"),"-m","pip","freeze"],"cosmic_ray_requirements")]:
        rc=run(cmd,dest,stem,env,120)
        if stem in ("cosmic_ray_version","cosmic_ray_requirements","benchmark_requirements"):
            need(rc==0,stem+" failed")
    results=[]
    for row in sorted(rows,key=lambda r:int(r["id"])):
        n=int(row["id"]); pid=f"P{n:02d}"; d=dest/pid; d.mkdir()
        src=d/row["arquivo"]; src.write_bytes((repo/"originais"/row["arquivo"]).read_bytes())
        worker=d/"baseline.json"
        cmd=[sys.executable,str(dest/"ce03_d_congelado.py"),"--worker",str(n),str(src),str(worker)]
        timed=["/usr/bin/time","-o",str(d/"baseline.time.txt"),"-f","wall_s=%e\nuser_s=%U\nsystem_s=%S\nmax_rss_kib=%M","/usr/bin/timeout","-k","5s","60s",*cmd]
        rc=run(timed,d,"baseline",env,75)
        w=json.loads(worker.read_text()) if worker.is_file() else {}
        status=w.get("status","INCONCLUSIVO")
        if rc==124: status="TIMEOUT"
        elif (rc,status) not in [(0,"PASS"),(1,"FAIL"),(2,"INCONCLUSIVO")]: status="TOOL_ERROR"
        # Each session contains exactly one program; even failing baselines receive a work order.
        # The test command is recorded for reproducibility, but no cosmic-ray exec is performed here.
        # In the next stage use worker JSON rather than assuming every nonzero exit means killed.
        config=("[cosmic-ray]\nmodule-path = "+json.dumps(src.name)+"\n"
                "timeout = 60.0\nexcluded-modules = []\n"
                "test-command = "+json.dumps(shlex.join(cmd[:-1]+[str(d/"mutation_worker.json")]))+"\n"
                '[cosmic-ray.distributor]\nname = "local"\n')
        (d/"config.toml").write_text(config,encoding="utf-8")
        irc=run([str(cr),"init","config.toml","session.sqlite"],d,"init",env,180)
        drc=run([str(cr),"dump","session.sqlite"],d,"dump",env,180) if irc==0 else None
        count=None
        if drc==0:
            try:
                jobs=[json.loads(l) for l in (d/"dump.stdout.log").read_text().splitlines() if l.strip()]
                count=len(jobs)
            except (ValueError,UnicodeError): pass
        need(sha(src.read_bytes())==row["sha256_original"],"Copy changed during initialization "+pid)
        entry={"program":pid,"file":src.name,"sha256":row["sha256_original"],
               "baseline_status":status,"baseline_exit":rc,"baseline_calls":w.get("chamadas"),
               "baseline_witness":w.get("contraexemplo"),"init_exit":irc,"dump_exit":drc,
               "dump_json_records":count,"eligible_for_primary_score":status=="PASS"}
        results.append(entry); save(dest/"results.json",results)
        with (dest/"results.csv").open("w",newline="",encoding="utf-8") as o:
            wr=csv.DictWriter(o,fieldnames=list(entry)); wr.writeheader(); wr.writerows(results)
        print(pid,status,"init",irc,"dump",drc,"records",count,flush=True)
    audit_sources(); need(not git(repo,"status","--porcelain"),"Git working tree changed"); need(sha((dest/"ce03_d_congelado.py").read_bytes())==PROPERTY_SHA,"Frozen worker changed")
    metadata.update(end=utc(),complete=True,programs_processed=len(results),
                    baseline_counts=dict(Counter(r["baseline_status"] for r in results)),
                    sessions_initialized=sum(r["init_exit"]==0 for r in results),
                    dumps_successful=sum(r["dump_exit"]==0 for r in results),
                    source_integrity_after=True,mutations_executed=0)
    save(dest/"metadata.json",metadata)
    paths=sorted(p for p in dest.rglob("*") if p.is_file())
    (dest/"SHA256SUMS.txt").write_text("".join(f"{sha(p.read_bytes())}  {p.relative_to(dest)}\n" for p in paths))
    print(json.dumps(metadata,ensure_ascii=False,indent=2))
    print("DIRETORIO_FINAL="+str(dest),flush=True)
    return 0 if metadata["sessions_initialized"]==40 and metadata["dumps_successful"]==40 else 2
if __name__=="__main__": sys.exit(main())
