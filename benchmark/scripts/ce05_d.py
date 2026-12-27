#!/usr/bin/env python3
"""CE05-D: sequential full-program campaign, 40 initial and 16 paired originals."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
from datetime import datetime, timezone


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--repo', type=Path, required=True)
    ap.add_argument('--esbmc88', type=Path, required=True)
    ap.add_argument('--output', type=Path, required=True)
    a = ap.parse_args()
    repo = a.repo.resolve()
    def git(*args):
        return subprocess.check_output(['git', '-C', str(repo), *args], text=True).strip()
    if git('rev-parse', 'HEAD') != '627443ad57a5a8c967d7e0fe84c1926db0179451' or git('status', '--porcelain'):
        raise SystemExit('Expected clean restored CE05 commit')
    manifest = {}
    for line in (repo/'SHA256SUMS.txt').read_text().splitlines():
        if line.strip():
            h, name = line.split(maxsplit=1)
            manifest[name.lstrip('*')] = h
    if len(manifest) != 135 or any(sha(repo/n) != h for n,h in manifest.items()):
        raise SystemExit('Historical manifest verification failed')
    bins = {'880': a.esbmc88.resolve()}
    if sha(bins['880']) != 'ff49af6b708bd0e5df3f6dd40f6db34f28dec3acee19812676e70414c934a0f1':
        raise SystemExit('Unexpected binary hash')
    files = sorted((repo/'lote_inicial').glob('*.py'))
    if len(files) != 40 or len(list((repo/'originais').glob('*.py'))) != 40:
        raise SystemExit('Expected 40 files in each variant')
    cases = [(f'P{p.name[:2]}', p.name) for p in files]
    paired = [(pid,n) for pid,n in cases if manifest['originais/'+n] != manifest['lote_inicial/'+n]]
    if len(paired) != 16 or len({pid for pid,n in cases}) != 40:
        raise SystemExit('Unexpected benchmark composition')
    versions = {}
    for key, binary in bins.items():
        version = subprocess.check_output([str(binary), '--version'], stderr=subprocess.STDOUT, text=True)
        if not re.search(r'\b'+('8.8.0' if key=='880' else '8.4.0').replace('.',r'\.')+r'\b', version):
            raise SystemExit(f'Unexpected version: {version}')
        versions[key] = {'path':str(binary), 'version':version, 'sha256':sha(binary)}
    out = a.output.resolve()/('CE05-D_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    out.mkdir(parents=True, exist_ok=False)
    env = dict(os.environ, LC_ALL='C')
    meta = {'start':now(), 'commit':git('rev-parse','HEAD'), 'binaries':versions, 'python':subprocess.check_output(['/usr/bin/python3','--version'],text=True).strip(), 'timeout_s':900,'kill_after_s':5,'unwind':20,'multi_property':False,'planned_cases':56,'address_space_kib':4194304,'cwd':str(repo),'PATH':env.get('PATH'),'manifest_sha256':sha(repo/'SHA256SUMS.txt')}
    (out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
    (out/'runner.py').write_bytes(Path(__file__).read_bytes())
    (out/'input_SHA256SUMS.txt').write_bytes((repo/'SHA256SUMS.txt').read_bytes())
    rows=[]
    for ver,binary in bins.items():
        for variant in ('lote_inicial','originais'):
            for pid,filename in (cases if variant=='lote_inicial' else paired):
                rel=f'{variant}/{filename}'
                source=repo/rel
                before=sha(source)
                if before!=manifest[rel] or sha(binary)!=versions[ver]['sha256']:
                    raise SystemExit('Input integrity changed')
                case=out/f'{ver}_{pid}_{variant}'
                case.mkdir()
                cmd=['/usr/bin/time','-f','wall_s=%e\nuser_s=%U\nsystem_s=%S\nmax_rss_kib=%M','-o',str(case/'time.txt'),'/usr/bin/timeout','--signal=TERM','--kill-after=5s','900s','/usr/bin/prlimit','--as=4294967296','--',str(binary),str(source),'--python','/usr/bin/python3','--z3','--floatbv','--unwind','20','--color','never']
                (case/'command.txt').write_text(shlex.join(cmd)+'\n')
                print(f'{now()} START {case.name}',flush=True)
                start=now()
                with (case/'stdout.log').open('wb') as stdout, (case/'stderr.log').open('wb') as stderr:
                    rc=subprocess.run(cmd,cwd=repo,env=env,stdout=stdout,stderr=stderr).returncode
                end=now()
                log='\n'.join((case/n).read_text(errors='replace') for n in ('stdout.log','stderr.log'))
                if rc==124: status='TIMEOUT'
                elif rc in (137,-9): status='SIGKILL_CAUSA_INDETERMINADA'
                elif rc in (134,-6): status='SIGABRT'
                elif rc in (139,-11): status='SIGSEGV'
                elif rc==0 and 'VERIFICATION SUCCESSFUL' in log: status='SUCCESSFUL'
                elif rc==1 and 'VERIFICATION FAILED' in log: status='FAILED_REVISAR_PROPRIEDADE'
                else: status='INCONCLUSIVO_REVISAR_LOG'
                metrics={}
                for line in (case/'time.txt').read_text(errors='replace').splitlines():
                    if '=' in line:
                        k,v=line.split('=',1); metrics[k]=v
                row={'version':ver,'program':pid,'variant':variant,'source':rel,'source_sha256':before,'start':start,'end':end,'exit_code':rc,'status':status,**{k:metrics.get(k,'') for k in ('wall_s','user_s','system_s','max_rss_kib')},'case_dir':case.name}
                (case/'result.json').write_text(json.dumps(row,indent=2)+'\n')
                rows.append(row)
                (out/'results.json').write_text(json.dumps(rows,indent=2)+'\n')
                with (out/'results.csv').open('w',newline='') as f:
                    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
                print(f'{now()} END {case.name} {status} rc={rc} wall={row["wall_s"]}',flush=True)
                if sha(source)!=before: raise SystemExit('Source changed during execution')
    meta['completed_cases']=len(rows)
    meta['end']=now()
    meta['source_integrity_after']=all(sha(repo/n)==h for n,h in manifest.items())
    (out/'metadata.json').write_text(json.dumps(meta,indent=2)+'\n')
    with (out/'SHA256SUMS.txt').open('w') as f:
        for p in sorted(out.rglob('*')):
            if p.is_file() and p!=out/'SHA256SUMS.txt': f.write(f'{sha(p)}  {p.relative_to(out)}\n')
    print('OUTPUT:',out,flush=True)
    if not meta['source_integrity_after']: raise SystemExit('Final integrity check failed')

if __name__=='__main__':
    main()
