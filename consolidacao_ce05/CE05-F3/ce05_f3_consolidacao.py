#!/usr/bin/env python3
"""CE05-F3: read-only audit and consolidation of the three immutable CE05-F archives.
No benchmark program, worker, or mutation tool is executed. Python standard library only.
"""
import argparse, collections, csv, datetime as dt, difflib, hashlib, io, json, re, sqlite3, statistics, tarfile, tempfile
from pathlib import Path, PurePosixPath

F0_SHA = "0c10177233ee30dbfb19cb868cb036a912b872a01900122c3596fb3c7d6f06ee"

COMMIT = "627443ad57a5a8c967d7e0fe84c1926db0179451"

PROP_SHA = "a3a47b8c0730a2bed5fae6eca369df0435cac1651460bd2fed416b3ec227e516"

SOURCE_MANIFEST = "0c3715a30bd08c0d74df2781ab7f7d4336fc25913cb82174fff007f085f2102d"

FREEZE_MANIFEST = "ae223ff48449950e1a4989429f7b598187f57e57f66e3bef336c692446128137"

PILOT = ("P01", "P35")

def require(ok, message):
    if not ok:
        raise RuntimeError(message)

def sha(blob):
    return hashlib.sha256(blob).hexdigest()

def load(b):
    return json.loads(b.decode("utf-8"))

def manifest(b):
    result = {}
    for line in b.decode("utf-8").splitlines():
        h, n = line.split(maxsplit=1)
        require(re.fullmatch("[0-9a-f]{64}", h) and n not in result, "Invalid or duplicate manifest row")
        result[n.lstrip("*")] = h
    return result

def read_f0(path):
    blob = path.read_bytes()
    require(sha(blob) == F0_SHA, "CE05-F0 archive differs from the audited attachment")
    data, root = {}, None
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as t:
        for member in t:
            pp = PurePosixPath(member.name)
            require(not pp.is_absolute() and ".." not in pp.parts and pp.parts,
                    "Invalid archive path")
            root = root or pp.parts[0]
            require(pp.parts[0] == root, "Unexpected archive root")
            if member.isdir():
                continue
            require(member.isfile() and len(pp.parts) > 1, "Unsupported archive member")
            name = str(PurePosixPath(*pp.parts[1:]))
            require(name not in data, f"Duplicate archive member: {name}")
            data[name] = t.extractfile(member).read()
    hashes = manifest(data["SHA256SUMS.txt"])
    require(len(hashes) == 668 and set(hashes) == set(data) - {"SHA256SUMS.txt"},
            "Unexpected CE05-F0 manifest coverage")
    for name, digest in hashes.items():
        require(sha(data[name]) == digest, "F0 hash mismatch: " + name)
    require(sha(data["ce03_d_congelado.py"]) == PROP_SHA, "Frozen worker differs")
    require(sha(data["manifesto_fontes.csv"]) == SOURCE_MANIFEST, "Source manifest differs")
    require(sha(data["SHA256SUMS_congelamento.txt"]) == FREEZE_MANIFEST,
            "Freeze manifest differs")
    freeze = manifest(data["SHA256SUMS_congelamento.txt"])
    require(len(freeze) == 108 and freeze["scripts/ce03_d.py"] == PROP_SHA,
            "Frozen worker is not covered by the historical manifest")
    meta = load(data["metadata.json"])
    require(meta["campaign"] == "CE05-F0" and meta["complete"] and
            meta["commit"] == COMMIT and meta["mutations_executed"] == 0,
            "Wrong campaign or completed state")
    require(data["cosmic_ray_version.stdout.log"].decode().strip() == "cosmic-ray, version 8.9.0",
            "Unexpected historical Cosmic Ray version")
    results = load(data["results.json"])
    original = list(csv.DictReader(io.StringIO(data["manifesto_fontes.csv"].decode("utf-8-sig"))))
    require(len(results) == len(original) == 40, "Expected 40 programs")
    sources = {f"P{int(row['id']):02d}": row for row in original}
    by_pid = {r["program"]: r for r in results}
    require(set(sources) == set(by_pid) == {f"P{i:02d}" for i in range(1, 41)}, "Program IDs differ")
    csv_rows = {r["program"]: r for r in csv.DictReader(io.StringIO(data["results.csv"].decode()))}
    require(set(csv_rows) == set(by_pid), "CSV and JSON programs differ")
    jobs, job_ids, keys = {}, set(), set()
    for pid, baseline in sorted(by_pid.items()):
        ref = sources[pid]
        name = ref["arquivo"]
        require(Path(name).name == name and baseline["file"] == name, "Invalid filename")
        require(sha(data[f"{pid}/{name}"]) == baseline["sha256"] == ref["sha256_original"],
                "Original copy differs: " + pid)
        w = load(data[f"{pid}/baseline.json"])
        require((w["status"], w["chamadas"], w["contraexemplo"]) ==
                (baseline["baseline_status"], baseline["baseline_calls"], baseline["baseline_witness"]),
                "Inconsistent baseline: " + pid)
        require(csv_rows[pid]["baseline_status"] == w["status"] and
                int(csv_rows[pid]["dump_json_records"]) == baseline["dump_json_records"],
                "Inconsistent CSV: " + pid)
        require((baseline["baseline_exit"], w["status"]) in {(0, "PASS"), (1, "FAIL")}
                and baseline["init_exit"] == baseline["dump_exit"] == 0,
                "Invalid baseline or work order: " + pid)
        items = [json.loads(line) for line in data[f"{pid}/dump.stdout.log"].decode().splitlines() if line.strip()]
        require(len(items) == baseline["dump_json_records"], "Dump count mismatch: " + pid)
        jobs[pid] = []
        with tempfile.TemporaryDirectory(prefix="ce05_f0_sqlite_") as td:
            dbpath = Path(td) / "session.sqlite"
            dbpath.write_bytes(data[f"{pid}/session.sqlite"])
            with sqlite3.connect(dbpath.as_uri() + "?mode=ro", uri=True) as db:
                require(db.execute("PRAGMA integrity_check").fetchone()[0] == "ok",
                        "Corrupt SQLite session: " + pid)
                require(db.execute("SELECT count(*) FROM work_results").fetchone()[0] == 0,
                        "F0 already contains executed mutants")
                rows = {r[0]: r[1:] for r in db.execute(
                    "SELECT job_id,module_path,operator_name,occurrence,start_pos_row,start_pos_col,"
                    "end_pos_row,end_pos_col,definition_name,operator_args FROM mutation_specs")}
                ids = {r[0] for r in db.execute("SELECT job_id FROM work_items")}
                require(ids == set(rows) == {item[0]["job_id"] for item in items}, "SQLite/dump ID mismatch")
                for job, result in items:
                    jid = job["job_id"]
                    require(result is None and jid not in job_ids and re.fullmatch("[0-9a-f]{32}", jid),
                            "Invalid or duplicate job")
                    require(len(job["mutations"]) == 1, "Only first-order mutation accepted")
                    m = job["mutations"][0]
                    r = rows[jid]
                    args = json.loads(r[8])
                    if isinstance(args, str):
                        args = json.loads(args)
                    require(r[:8] == (m["module_path"], m["operator_name"], m["occurrence"],
                            *m["start_pos"], *m["end_pos"], m["definition_name"])
                            and args == m["operator_args"] == {} and m["module_path"] == name,
                            "SQLite/dump mutation differs or operator args unsupported")
                    key = (pid, m["operator_name"], m["occurrence"])
                    require(key not in keys, "Duplicate mutation specification")
                    job_ids.add(jid)
                    keys.add(key)
                    jobs[pid].append({"program": pid, "job_id": jid, **m})
        jobs[pid].sort(key=lambda x: (x["operator_name"], x["occurrence"], x["job_id"]))
    eligibility = {pid for pid, row in by_pid.items() if row["baseline_status"] == "PASS"}
    require(set(by_pid) - eligibility == {"P21", "P23"}, "Unexpected baseline failures")
    require(len(job_ids) == 4389 and sum(len(jobs[p]) for p in eligibility) == 4141,
            "Unexpected mutation universe")
    audit = {"archive_sha256": F0_SHA, "hashes_verified": len(hashes),
             "original_copies_verified": len(sources), "sqlite_sessions_verified": len(jobs),
             "first_order_jobs": len(job_ids), "unexecuted_jobs": len(job_ids),
             "eligible_programs": sorted(eligibility),
             "excluded_programs": {pid: by_pid[pid] for pid in sorted(set(by_pid) - eligibility)},
             "eligible_jobs": sum(len(jobs[p]) for p in eligibility),
             "excluded_jobs": sum(len(jobs[p]) for p in set(by_pid) - eligibility)}
    return data, sources, by_pid, jobs, audit

F1_SHA = "04b54ad78744c562a47061917becb4ae267e33bf710dc09a18c4d18b0e4f7ae4"

F1_RUNNER_SHA = "7b61baddc3e0053e9e891d9fe88ccad89a8a4b2f4de7140fc24768b009ba2c46"

F1_COUNTS = {"KILLED": 10, "SURVIVED": 164, "INCONCLUSIVE": 5}

def read_verified_archive(path, expected, expected_files):
    blob = path.read_bytes()
    require(sha(blob) == expected, "Archive differs from its independently audited SHA-256: " + str(path))
    data, root = {}, None
    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as t:
        for member in t:
            pp = PurePosixPath(member.name)
            require(pp.parts and not pp.is_absolute() and ".." not in pp.parts, "Invalid archive path")
            root = root or pp.parts[0]
            require(pp.parts[0] == root, "Unexpected archive root")
            if member.isdir():
                continue
            require(member.isfile() and len(pp.parts) > 1, "Invalid archive member")
            name = PurePosixPath(*pp.parts[1:]).as_posix()
            require(name not in data, "Duplicate archive member")
            data[name] = t.extractfile(member).read()
    m = manifest(data["SHA256SUMS.txt"])
    require(len(m) == expected_files and set(m) == set(data) - {"SHA256SUMS.txt"},
            "Incomplete archive manifest")
    for name, digest in m.items():
        require(sha(data[name]) == digest, "Archive member differs: " + name)
    return data

def mutation_diff(original, mutant, name):
    return "".join(difflib.unified_diff(
        original.decode("utf-8", errors="replace").splitlines(keepends=True),
        mutant.decode("utf-8", errors="replace").splitlines(keepends=True),
        fromfile="original/" + name, tofile="mutant/" + name)).encode("utf-8")

def audit_f1(path, f0, jobs):
    d = read_verified_archive(path, F1_SHA, 2362)
    meta = load(d["metadata.json"])
    require(meta["campaign"] == "CE05-F1" and meta["scope"] == "pilot" and meta["complete"]
            and meta["source_integrity_after"] and meta["pending_jobs"] == 0
            and meta["commit"] == COMMIT and meta["f0_sha256"] == F0_SHA
            and meta["frozen_worker_sha256"] == PROP_SHA and meta["counts"] == F1_COUNTS
            and meta["planned_jobs"] == meta["completed_jobs"] == 179, "Invalid pilot metadata")
    require(sha(d["runner.py"]) == F1_RUNNER_SHA, "F1 runner differs")
    for name in ("SHA256SUMS_congelamento.txt", "manifesto_fontes.csv", "metadata.json", "results.csv"):
        require(d["F0_" + name] == f0[name], "F1/F0 evidence differs: " + name)
    for name in ("ce03_d_congelado.py", "benchmark_requirements.stdout.log", "cosmic_ray_requirements.stdout.log"):
        require(d[name] == f0[name], "F1/F0 environment or property differs: " + name)
    expected = [j for p in PILOT for j in jobs[p]]
    require(load(d["work_orders.json"]) == expected, "Unexpected F1 work order identity or order")
    rows = load(d["results.json"])
    csv_rows = list(csv.DictReader(io.StringIO(d["results.csv"].decode("utf-8"))))
    require(len(rows) == len(csv_rows) == len(expected) == 179, "F1 count mismatch")
    require(collections.Counter(r["status"] for r in rows) == F1_COUNTS, "F1 result count mismatch")
    for row, csv_row, job in zip(rows, csv_rows, expected):
        for k, v in job.items():
            require(row[k] == v, "F1 work order/result mismatch")
        for key, value in csv_row.items():
            v = row[key]
            require(value == (json.dumps(v, ensure_ascii=False) if isinstance(v, (dict, list))
                              else "" if v is None else str(v)), "F1 CSV/JSON mismatch")
        pid, jid, name = job["program"], job["job_id"], job["module_path"]
        prefix = f"jobs/{pid}/{jid}/"
        original, mutant = f0[f"{pid}/{name}"], d[prefix + "work/" + name]
        require(sha(original) == row["sha256_original"] and sha(mutant) == row["sha256_mutant"]
                and original != mutant, "F1 mutant source mismatch")
        require(d[prefix + "mutation.diff"] == mutation_diff(original, mutant, name), "F1 diff mismatch")
        require(load(d[prefix + "work_order.json"]) == job and load(d[prefix + "result.json"]) == row,
                "F1 individual evidence mismatch")
        w = load(d[prefix + "worker.json"])
        require(w == row["worker"] and row["apply_exit"] == 0 and
                (row["test_exit"], w["status"], row["status"]) in
                {(0, "PASS", "SURVIVED"), (1, "FAIL", "KILLED"), (2, "INCONCLUSIVO", "INCONCLUSIVE")},
                "F1 worker classification mismatch")
        require(w["chamadas"] > 0 and bool(w["contraexemplo"]) == (row["status"] == "KILLED"),
                "F1 worker witness mismatch")
        for stem in ("apply", "test"):
            for suffix in (".command.txt", ".stdout.log", ".stderr.log", ".time.txt"):
                require(prefix + stem + suffix in d, "F1 log missing")
    for pid in PILOT:
        name = jobs[pid][0]["module_path"]
        require(d[f"baseline_recheck/{pid}/{name}"] == f0[f"{pid}/{name}"] and
                load(d[f"baseline_recheck/{pid}/worker.json"]) ==
                {"status": "PASS", "chamadas": 1000, "contraexemplo": None}, "F1 baseline differs")
    return d, rows


F2_SHA = "3dd5b4bd3366a935f6cfdeb742d96d84a2469da0a50b7c82345b442c68586c63"
F2_RUNNER_SHA = "20604927411cd5f03ad9cf7b1388c6423f684f6e144fe51064afefb20a95376a"
F2_COUNTS = {"KILLED":600,"SURVIVED":2748,"INCONCLUSIVE":613,"TOOL_ERROR":1}
STATES = ("KILLED","SURVIVED","INCONCLUSIVE","TOOL_ERROR","TIMEOUT","APPLY_ERROR","INVALID_MUTANT","NO_CHANGE")
EXCLUDED = "EXCLUDED_BASELINE_FAIL"

def check_csv_json(csv_blob, rows, context):
    csvrows = list(csv.DictReader(io.StringIO(csv_blob.decode("utf-8"))))
    require(len(csvrows) == len(rows), context + " CSV count mismatch")
    for c,r in zip(csvrows,rows):
        for k,v in c.items():
            x=r[k]
            require(v==(json.dumps(x,ensure_ascii=False) if isinstance(x,(dict,list)) else
                        "" if x is None else str(x)), context+" CSV/JSON mismatch")

def read_f2(path, f0, f1, sources, baselines, jobs, audit):
    d=read_verified_archive(path,F2_SHA,55780)
    m=load(d["metadata.json"])
    scope=load(d["scope.json"])
    selected=sorted(set(audit["eligible_programs"])-set(PILOT))
    expected=[j for p in selected for j in jobs[p]]
    require(m["campaign"]=="CE05-F2" and m["complete"] and m["source_integrity_after"]
            and m["commit"]==COMMIT and m["f0_sha256"]==F0_SHA and m["f1_sha256"]==F1_SHA
            and m["frozen_worker_sha256"]==PROP_SHA and m["planned_jobs"]==m["completed_jobs"]==3962
            and m["pending_jobs"]==0 and m["counts"]==F2_COUNTS and m["programs"]==selected,
            "F2 metadata mismatch")
    require(scope=={"campaign":"CE05-F2","f0_sha256":F0_SHA,"f1_sha256":F1_SHA,"eligible_total":4141,
                    "pilot_jobs_reused":179,"planned_jobs":3962,"programs":selected,
                    "excluded_baselines":["P21","P23"],"pilot_programs":list(PILOT)},"F2 scope mismatch")
    require(sha(d["runner.py"])==F2_RUNNER_SHA and sha(d["ce03_d_congelado.py"])==PROP_SHA,
            "F2 runner/property mismatch")
    for k in ("manifesto_fontes.csv","SHA256SUMS_congelamento.txt","metadata.json","results.csv"):
        require(d["F0_"+k]==f0[k],"F2/F0 historical artifact mismatch: "+k)
    for k in ("metadata.json","results.csv","results.json","work_orders.json","SHA256SUMS.txt"):
        require(d["F1_"+k]==f1[k],"F2/F1 historical artifact mismatch: "+k)
    require(load(d["work_orders.json"])==expected,"F2 work order mismatch")
    rows=load(d["results.json"])
    require(len(rows)==len(expected)==3962,"F2 result count mismatch")
    check_csv_json(d["results.csv"],rows,"F2")
    grouped=collections.defaultdict(dict)
    for n,b in d.items():
        parts=n.split("/",3)
        if len(parts)==4 and parts[0]=="jobs":
            grouped[(parts[1],parts[2])][parts[3]]=b
    require(set(grouped)=={(j["program"],j["job_id"]) for j in expected},"F2 job directories mismatch")
    for row,job in zip(rows,expected):
        pid,jid,name=job["program"],job["job_id"],job["module_path"]
        q=grouped[(pid,jid)]
        require(all(row[k]==v for k,v in job.items()),"F2 order/result mismatch: "+jid)
        require(load(q["work_order.json"])==job and load(q["result.json"])==row,
                "F2 individual result mismatch: "+jid)
        hashes=manifest(q["checkpoint.sha256"])
        require(set(hashes)==set(q)-{"checkpoint.sha256"},"Checkpoint coverage mismatch: "+jid)
        for n,h in hashes.items():
            require(sha(q[n])==h,"Checkpoint hash mismatch: "+jid+"/"+n)
        orig,mut=f0[f"{pid}/{name}"],q["work/"+name]
        require(sha(orig)==row["sha256_original"] and sha(mut)==row["sha256_mutant"] and orig!=mut
                and q["mutation.diff"]==mutation_diff(orig,mut,name) and row["apply_exit"]==0,
                "F2 source/diff mismatch: "+jid)
        for stem in ("apply","test"):
            for suffix in (".command.txt",".stdout.log",".stderr.log",".time.txt"):
                require(stem+suffix in q,"F2 log missing: "+jid)
        if row["status"]=="TOOL_ERROR":
            require(row["worker"] is None and "worker.json" not in q and row["test_exit"]==1,
                    "Unexpected tool error evidence: "+jid)
        else:
            w=load(q["worker.json"])
            require(w==row["worker"] and
                    (row["test_exit"],w["status"],row["status"]) in
                    {(0,"PASS","SURVIVED"),(1,"FAIL","KILLED"),(2,"INCONCLUSIVO","INCONCLUSIVE")},
                    "F2 classification mismatch: "+jid)
            require(w["chamadas"]>0 and bool(w["contraexemplo"])==(row["status"]=="KILLED"),
                    "F2 witness mismatch: "+jid)
    require(collections.Counter(r["status"] for r in rows)==m["counts"],"F2 counters mismatch")
    for pid in selected:
        name=sources[pid]["arquivo"]
        require(d[f"baseline_recheck/{pid}/{name}"]==f0[f"{pid}/{name}"] and
                load(d[f"baseline_recheck/{pid}/worker.json"])==
                {"status":"PASS","chamadas":baselines[pid]["baseline_calls"],"contraexemplo":None},
                "F2 baseline mismatch: "+pid)
        require(collections.Counter(r["status"] for r in rows if r["program"]==pid)==m["per_program"][pid],
                "F2 program counter mismatch: "+pid)
    require(len(m["runs"])==1 and m["runs"][0]["outcome"]=="COMPLETE","Unexpected F2 run state")
    for run in m["runs"]:
        for n in ("benchmark_requirements.stdout.log","cosmic_ray_requirements.stdout.log"):
            require(d[f"runs/{run['id']}/{n}"]==f0[n],"F2 environment differs")
    return d,rows

def pct(n,d):
    return round(100*n/d,8) if d else None

def summarize(rs):
    c=collections.Counter(r["status"] for r in rs)
    n=len(rs); k=c["KILLED"]; s=c["SURVIVED"]; eligible=n-c[EXCLUDED]
    return {"generated":n,"eligible":eligible,"excluded_baseline_fail":c[EXCLUDED],
            **{x.lower():c[x] for x in STATES},
            "conclusive":k+s,"unresolved":eligible-k-s,
            "ms_conclusive_pct":pct(k,k+s),"detected_all_eligible_pct":pct(k,eligible),
            "conclusive_pct":pct(k+s,eligible)}

def write_csv(p, rows):
    require(bool(rows),"Empty output")
    with p.open("w",encoding="utf-8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        for row in rows:
            w.writerow({k:json.dumps(v,ensure_ascii=False,sort_keys=True) if isinstance(v,(dict,list))
                        else "" if v is None else v for k,v in row.items()})

def elapsed(meta):
    return (dt.datetime.fromisoformat(meta["end_utc"])-dt.datetime.fromisoformat(meta["start_utc"])).total_seconds()

def diagnostic(stderr):
    # Preserve exact exception messages printed by the recorded worker; no execution/reclassification.
    entries=re.findall(r"^\s*(?:\|\s*)?([A-Za-z_][\w.]*(?:Error|Exception|Failure))(?::[^\r\n]*)?$",
                       stderr,re.M)
    err_lines=re.findall(r"^\s*(?:\|\s*)?(TypeError:[^\r\n]*)$",stderr,re.M)
    return sorted(set(entries)),err_lines[-1].strip() if err_lines else None,"ExceptionGroup: Hypothesis found" in stderr

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--f0",required=True,type=Path)
    ap.add_argument("--f1",required=True,type=Path)
    ap.add_argument("--f2",required=True,type=Path)
    ap.add_argument("--output",required=True,type=Path)
    a=ap.parse_args()
    f0,sources,baselines,jobs,audit=read_f0(a.f0)
    print("F0 verified: 668 hashes / 4389 work orders",flush=True)
    f1,pilot=audit_f1(a.f1,f0,jobs)
    print("F1 verified: 2362 hashes / 179 results",flush=True)
    f2,full=read_f2(a.f2,f0,f1,sources,baselines,jobs,audit)
    print("F2 verified: 55780 hashes / 3962 checkpoints",flush=True)
    pids={r["job_id"] for r in pilot}; fids={r["job_id"] for r in full}
    require(len(pids)==179 and len(fids)==3962 and not pids&fids,"Duplicate/missing executed IDs")
    require(pids|fids=={j["job_id"] for p in audit["eligible_programs"] for j in jobs[p]},"Incomplete eligible scope")
    require(collections.Counter(r["status"] for r in pilot+full)==load(f2["metadata.json"])["combined_F1_F2_counts"],
            "Combined count mismatch")
    executed={r["job_id"]:("CE05-F1",f1,r) for r in pilot}
    executed.update({r["job_id"]:("CE05-F2",f2,r) for r in full})
    matrix=[]; diagnostics=[]; all_calls=0
    for pid in sorted(jobs):
        for job in jobs[pid]:
            jid=job["job_id"]; fn=job["module_path"]; ref=sources[pid]
            rec=executed.get(jid); st=rec[2]["status"] if rec else EXCLUDED
            campaign,d,r=rec if rec else ("CE05-F0",{},None)
            prefix=f"jobs/{pid}/{jid}/" if r else f"{pid}/dump.stdout.log"
            w=r["worker"] if r else None
            witness=(w or {}).get("contraexemplo") or {}
            excs,msg,group=diagnostic(d[prefix+"test.stderr.log"].decode("utf-8",errors="replace")) if r else ([],None,False)
            if w: all_calls+=w["chamadas"]
            row={"program":pid,"file":fn,"baseline_status":baselines[pid]["baseline_status"],
                 "baseline_calls":baselines[pid]["baseline_calls"],"reference_class":ref["classe_referencia"],
                 "eligible":rec is not None,"campaign":campaign,"job_id":jid,"operator":job["operator_name"],
                 "occurrence":job["occurrence"],"definition_name":job["definition_name"],
                 "start_pos":job["start_pos"],"end_pos":job["end_pos"],"status":st,
                 "sha256_original":ref["sha256_original"],"sha256_mutant":r["sha256_mutant"] if r else None,
                 "apply_exit":r["apply_exit"] if r else None,"test_exit":r["test_exit"] if r else None,
                 "worker_calls":w["chamadas"] if w else None,"worker_witness_type":witness.get("tipo"),
                 "worker_witness_message":witness.get("mensagem"),"worker_witness_inputs":witness.get("entradas"),
                 "traceback_exception_types":excs,"exception_group":group,"type_error_message":msg,
                 "evidence_path":prefix}
            matrix.append(row)
            if st in ("INCONCLUSIVE","TOOL_ERROR") or group:
                diagnostics.append({k:row[k] for k in ("program","job_id","campaign","operator","definition_name","status",
                                                        "test_exit","worker_witness_type","traceback_exception_types",
                                                        "exception_group","type_error_message","evidence_path")})
    require(len(matrix)==4389 and len({r["job_id"] for r in matrix})==4389,"Matrix universe mismatch")
    metrics=summarize(matrix)
    require(metrics["eligible"]==4141 and metrics["excluded_baseline_fail"]==248 and
            (metrics["killed"],metrics["survived"],metrics["inconclusive"],metrics["tool_error"])==(610,2912,618,1),
            "Unexpected global metrics")
    by_program=[{"program":p,"file":sources[p]["arquivo"],
                 "baseline_status":baselines[p]["baseline_status"],
                 "baseline_calls":baselines[p]["baseline_calls"],
                 **summarize([r for r in matrix if r["program"]==p])} for p in sorted(jobs)]
    by_op=[{"operator":op,**summarize([r for r in matrix if r["operator"]==op])}
           for op in sorted({r["operator"] for r in matrix})]
    scores=[r["ms_conclusive_pct"] for r in by_program if r["eligible"]]
    inc=[r for r in matrix if r["status"]=="INCONCLUSIVE"]
    err=[r for r in matrix if r["status"]=="TOOL_ERROR"]
    groups=[r for r in matrix if r["exception_group"]]
    require(len(inc)==618 and all("TypeError" in r["traceback_exception_types"] for r in inc),"Unexpected inconclusive evidence")
    require(len(err)==1 and err[0]["program"]=="P37" and err[0]["type_error_message"],"Unexpected error evidence")
    require(len(groups)==73 and all(r["status"]=="KILLED" for r in groups),"Unexpected exception-group evidence")
    info={"campaign":"CE05-F3","purpose":"read-only consolidation, no additional mutant execution",
          "input_sha256":{"CE05-F0":F0_SHA,"CE05-F1":F1_SHA,"CE05-F2":F2_SHA},
          "commit":COMMIT,"frozen_worker_sha256":PROP_SHA,
          "hashes_audited":{"CE05-F0":668,"CE05-F1":2362,"CE05-F2":55780},
          "baseline":{"total":40,"pass":38,"fail":2,
                      "excluded_programs":["P21","P23"],"rechecks_pass":38},
          "metrics":metrics,
          "programs_with_at_least_one_killed":sum(r["killed"]>0 for r in by_program),
          "macro_mean_ms_pct":round(statistics.mean(scores),8),
          "median_program_ms_pct":round(statistics.median(scores),8),
          "duration_s":{"CE05-F1":elapsed(load(f1["metadata.json"])),
                        "CE05-F2":elapsed(load(f2["metadata.json"]))},
          "mutant_worker_calls_recorded":all_calls,
          "exception_groups_killed":len(groups),
          "killed_last_witness_types":dict(collections.Counter(r["worker_witness_type"] for r in matrix if r["status"]=="KILLED")),
          "inconclusive_traceback_type_error_messages":dict(collections.Counter(r["type_error_message"] for r in inc)),
          "tool_error_job":err[0],"pending_execution":0,
          "limitations":["metrics conditioned on the frozen worker and generated mutation universe",
                         "survivors not proven equivalent","inconclusive/tool error not reclassified",
                         "repository integrity declared by local runner, source copies independently verified",
                         "automatic mutant campaign is separate from manually seeded defects, not directly compared with BMC"]}
    o=a.output
    require(not o.exists(),"Output directory already exists; choose a new directory")
    o.mkdir(parents=True)
    write_csv(o/"matriz_mutantes_ce05_f3.csv",matrix)
    write_csv(o/"metricas_por_programa.csv",by_program)
    write_csv(o/"metricas_por_operador.csv",by_op)
    write_csv(o/"diagnosticos_ce05_f3.csv",diagnostics)
    (o/"resumo_ce05_f3.json").write_text(json.dumps(info,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(metrics,ensure_ascii=False,indent=2),flush=True)
    print("AUDIT_AND_CONSOLIDATION_OK="+str(o.resolve()),flush=True)

if __name__=="__main__":
    main()
