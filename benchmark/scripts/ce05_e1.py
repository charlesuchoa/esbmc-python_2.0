#!/usr/bin/env python3
"""CE05-E.1: exact binary64 witness replay; optional P01 domain-guard BMC.
No historical file is modified. Python 3.12+; standard library only.
"""
import argparse, ast, csv, hashlib, io, json, math, os, re, shlex, struct
import subprocess, sys, tarfile, zipfile
from datetime import datetime, timezone
from pathlib import Path

ARCHIVE_SHA = "422be479877ce03490107f096faaaaea5d514b08afb841ad15ff3b82e1d5d731"
BINARY_SHA = "ff49af6b708bd0e5df3f6dd40f6db34f28dec3acee19812676e70414c934a0f1"
MANIFEST_SHA = "0c3715a30bd08c0d74df2781ab7f7d4336fc25913cb82174fff007f085f2102d"

def sha(data): return hashlib.sha256(data).hexdigest()
def require(condition, message):
    if not condition: raise RuntimeError(message)
def dump(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2, allow_nan=False)+"\n", encoding="utf-8")
def manifest(data):
    return {line.split(maxsplit=1)[1].lstrip("*"): line.split()[0]
            for line in data.decode().splitlines() if line.strip()}
def audit(data, expected):
    for name, digest in expected.items():
        require(name in data and sha(data[name]) == digest, "Hash divergente: "+name)
def tar_data(blob, strip=False):
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:*") as t:
        result={}
        for m in t.getmembers():
            if m.isfile():
                name=m.name.split("/",1)[1] if strip else m.name
                require(name not in result, "Entrada duplicada: "+name)
                result[name]=t.extractfile(m).read()
        return result
def namespace(data, name):
    ns={"__name__":"ce05_replay", "__file__":name}
    exec(compile(data,name,"exec"),ns)
    return ns
def outcome(call):
    try: return {"status":"PASS","value":repr(call())}
    except Exception as e: return {"status":type(e).__name__,"value":str(e)}
def witness(log, source, fn):
    tree=ast.parse(source)
    node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==fn)
    types={a.arg:ast.unparse(a.annotation) for a in node.args.args}
    values={}; raw={}
    trace=log.split("[Counterexample]",1)[1].split("Violated property:",1)[0]
    for name, decimal, bits in re.findall(r"^\s+(\w+) = ([^\n]+?) \(([01 ]+)\)\s*$",trace,re.M):
        if name not in types or name in values: continue
        bits=bits.replace(" ","")
        require(len(bits)==64,"Largura inesperada: "+name)
        word=int(bits,2)
        if types[name]=="float": value=struct.unpack(">d",word.to_bytes(8,"big"))[0]
        elif types[name]=="int": value=int.from_bytes(word.to_bytes(8,"big"),"big",signed=True)
        else: raise RuntimeError("Tipo inesperado: "+types[name])
        values[name]=value; raw[name]={"bits":bits,"hex":f"{word:016x}","decimal_log":decimal,"value":repr(value)}
    if fn=="corrente" and "tensao_v" not in values:
        values["tensao_v"]=12.0
        raw["tensao_v"]={"value":"12.0","origin":"valor concreto escolhido; ausente do trace"}
    require(set(values)==set(types),"Parametros ausentes: "+str(set(types)-set(values)))
    return [values[a.arg] for a in node.args.args],raw

def full_property(p,m,x):
    if p=="P01": return m["corrente"](*x)
    if p=="P02": y=m["divisor_sem_carga"](10.0,*x); ok=y<5.0
    elif p=="P03": y=m["serie"](list(x)); ok=y>0.0
    elif p=="P04": y=m["saida_ponte"](5.0,*([x[0]]*4)); ok=y==0.0
    elif p=="P05": y=m["tensao_carga"](x[0],1000.0,.001,0.0); ok=y==0.0
    elif p=="P09": y=m["corrente_crescimento"](x[0],12.0,.5,0.0); ok=y==0.0
    elif p=="P12": y=m["potencia_ativa"](220.0,10.0,x[0]); ok=0.0<=y<=m["potencia_aparente"](220.0,10.0)
    elif p=="P15": y=m["tensao_secundaria"](x[0],1000,200); ok=0.0<y<x[0]
    elif p=="P18": y=m["escorregamento"](1800.0,x[0]); ok=0.0<y<1.0
    elif p=="P22":
        ir=m["corrente_resistor"](15.0,5.1,330.0); y=m["corrente_zener"](ir,m["corrente_carga"](5.1,x[0])); ok=0.0<y<ir
    elif p=="P25": y=m["ganho_inversor"](x[0],10000.0); ok=y<0.0
    elif p=="P28": y=m["codigo_adc"](x[0],3.3,12); ok=0<=y<=4095
    elif p=="P31": y=m["rms"](list(x)); ok=math.isclose(y,math.sqrt(sum(v*v for v in x)/4),rel_tol=1e-12,abs_tol=1e-12)
    elif p=="P35":
        y=m["atua"](*x)
        if y: m["tempo_iec_normal_inverso"](*x,.2)
        ok=not y or x[0]>x[1]
    elif p=="P38": y=m["atualizar_soc"](*x,60.0,1.0); ok=y<=x[0]
    elif p=="P39": y=m["decidir_perturbacao"](*x,.5); ok=y<0.0
    else: raise ValueError(p)
    if not ok: raise AssertionError("valor="+repr(y))
    return y

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("archive",type=Path)
    g=ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--repo",type=Path); g.add_argument("--source-zip",type=Path)
    ap.add_argument("--output",type=Path,default=Path("resultados"))
    ap.add_argument("--esbmc",type=Path)
    a=ap.parse_args()
    require(not sys.flags.optimize,"Execute sem -O: assercoes devem estar habilitadas")
    blob=a.archive.read_bytes(); require(sha(blob)==ARCHIVE_SHA,"Arquivo CE05-E diferente")
    data=tar_data(blob,True); outer=manifest(data["SHA256SUMS.txt"]); audit(data,outer)
    require(set(data)==set(outer)|{"SHA256SUMS.txt"},"Conteudo inesperado no pacote")
    meta=json.loads(data["metadata.json"])
    freeze=tar_data(data["propriedades_congeladas.tar.gz"])
    require(sha(data["propriedades_congeladas.tar.gz"])==meta["archive_sha256"],"Arquivo congelado divergente")
    require(sha(data["SHA256SUMS_congelamento.txt"])==meta["freeze_manifest_sha256"],"Manifesto congelado divergente")
    frozen=manifest(data["SHA256SUMS_congelamento.txt"]); audit(freeze,frozen)
    rows=json.loads(data["results.json"]); require(len(rows)==32,"Quantidade inesperada")
    for row in rows:
        name=row["source"]; require(sha(data["snapshot/"+name])==row["source_sha256"] and data["snapshot/"+name]==freeze[name],"Modelo divergente")
    if a.repo:
        read=lambda n:(a.repo/n).read_bytes()
    else:
        z=zipfile.ZipFile(a.source_zip)
        read=lambda n:z.read("benchmark_verificacao_python_v1/"+n)
    mbytes=read("documentacao/manifesto.csv")
    require(sha(mbytes)==MANIFEST_SHA,"Manifesto de fontes diferente")
    sources={}; source_manifest=list(csv.DictReader(io.StringIO(mbytes.decode("utf-8-sig"))))
    for row in source_manifest:
        for v,folder,k in [("original","originais","sha256_original"),("mutante","lote_inicial","sha256_lote_inicial")]:
            name=folder+"/"+row["arquivo"]; code=read(name); require(sha(code)==row[k],"Fonte divergente: "+name)
            sources["P"+row["id"],v]=(name,code)
    dest=a.output.resolve()/("CE05-E1_"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ"))
    dest.mkdir(parents=True)
    (dest/"runner.py").write_bytes(Path(__file__).read_bytes())
    (dest/"manifesto_fontes.csv").write_bytes(mbytes)
    results=[]
    for p in sorted({row["program"] for row in rows}):
        pair={row["variant"]:row for row in rows if row["program"]==p}
        for origin in (["mutante","original"] if p=="P01" else ["mutante"]):
            row=pair[origin]
            args,raw=witness(data[row["case_dir"]+"/stderr.log"].decode(),data["snapshot/"+row["source"]],row["function"])
            entry={"program":p,"witness_from":origin,"inputs":raw}
            for v in ("original","mutante"):
                q=pair[v]; name=q["source"]; model=namespace(data["snapshot/"+name],name)
                entry["model_"+v]=outcome(lambda:model[q["function"]](*args))
                fname,code=sources[p,v]; full=namespace(code,fname)
                entry["full_"+v]=outcome(lambda:full_property(p,full,args))
            entry["differential_confirmed"]=(entry["model_original"]["status"]=="PASS" and entry["model_mutante"]["status"]=="AssertionError" and entry["full_original"]["status"]=="PASS" and entry["full_mutante"]["status"] in ("AssertionError","ZeroDivisionError","ValueError"))
            results.append(entry); print(p,origin,entry["model_original"],entry["model_mutante"],entry["full_original"],entry["full_mutante"],flush=True)
    dump(dest/"replay.json",results)
    with (dest/"replay.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.writer(f); w.writerow(["program","witness_from","inputs","model_original","model_mutante","full_original","full_mutante","differential_confirmed"])
        for e in results: w.writerow([e["program"],e["witness_from"],json.dumps(e["inputs"]),*[e[k]["status"]+": "+e[k]["value"] for k in ("model_original","model_mutante","full_original","full_mutante")],e["differential_confirmed"]])
    # Preserve frozen bytes as a prefix; add a wrapper that guards the entire call.
    wrapper=b"\n\ndef verificar_p01(tensao_v: float, resistencia_ohm: float) -> None:\n    if resistencia_ohm > 0.0:\n        corrente(tensao_v, resistencia_ohm)\n"
    bmc=[]
    for row in rows:
        if row["program"]!="P01": continue
        v=row["variant"]; d=dest/("P01_"+v); d.mkdir()
        model=d/"modelo.py"; model.write_bytes(data["snapshot/"+row["source"]]+wrapper)
        if a.esbmc:
            binary=a.esbmc.resolve(); require(sha(binary.read_bytes())==BINARY_SHA,"Binario ESBMC divergente")
            cmd=["/usr/bin/time","-o",str(d/"time.txt"),"-f","wall_s=%e\nuser_s=%U\nsystem_s=%S\nmax_rss_kib=%M","/usr/bin/timeout","-k","5s","900s","/usr/bin/prlimit","--as=4294967296","--",str(binary),"--python","/usr/bin/python3","--z3","--floatbv","--unwind","20","--color","never","--function","verificar_p01","--assign-param-nondet",str(model)]
            (d/"command.txt").write_text("cd "+shlex.quote(str(d))+"\n"+shlex.join(cmd)+"\n")
            env=dict(os.environ,LC_ALL="C",LANG="C",PYTHONDONTWRITEBYTECODE="1",PYTHONHASHSEED="0")
            with (d/"stdout.log").open("wb") as o,(d/"stderr.log").open("wb") as e:
                rc=subprocess.run(cmd,cwd=d,env=env,stdout=o,stderr=e).returncode
            log=(d/"stderr.log").read_text(errors="replace")+(d/"stdout.log").read_text(errors="replace")
            status="SUCCESSFUL" if rc==0 and "VERIFICATION SUCCESSFUL" in log else "FAILED_REVISAR_PROPRIEDADE" if rc==1 and "VERIFICATION FAILED" in log else "TIMEOUT" if rc==124 else "INCONCLUSIVO"
            bmc.append({"variant":v,"exit_code":rc,"status":status,"model_sha256":sha(model.read_bytes())})
    dump(dest/"metadata.json",{"campaign":"CE05-E1","python":sys.version,"archive_sha256":sha(blob),"outer_verified":len(outer),"frozen_verified":len(frozen),"full_sources_verified":len(sources),"replays":len(results),"mutant_witnesses_confirmed":sum(e["differential_confirmed"] for e in results if e["witness_from"]=="mutante"),"bmc":bmc,"note":"P01 tensao_v=12.0 escolhida; demais entradas recuperadas dos bits. P05 R=1000 C=.001 t=0; P35 TMS=.2 escolhidos conforme especializacao."})
    paths=sorted(p for p in dest.rglob("*") if p.is_file())
    (dest/"SHA256SUMS.txt").write_text("".join(f"{sha(p.read_bytes())}  {p.relative_to(dest)}\n" for p in paths))
    print("DIRETORIO_FINAL="+str(dest))
if __name__=="__main__": main()
