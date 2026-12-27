#!/usr/bin/env python3
"""Audit CE05-C from recorded evidence, without rerunning or importing benchmark code."""
import argparse
import ast
from collections import Counter
import csv
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import shlex
import statistics
import tarfile
import zipfile

EXECUTOR_SHA = '8070251cc0823133ade75f8d13c4eb5e467f8531368883e364f45bd7d0ef96a9'
COMMIT = '627443ad57a5a8c967d7e0fe84c1926db0179451'
PROP_SHA = 'a3a47b8c0730a2bed5fae6eca369df0435cac1651460bd2fed416b3ec227e516'
MANIFEST_SHA = '0c3715a30bd08c0d74df2781ab7f7d4336fc25913cb82174fff007f085f2102d'
HIST_SHA = '652d60030514668b695dd7369646450575fafc3403471366ac5b80f7a4785d12'
TOOLS = ('python','bandit','flake8','hypothesis')

def need(c, msg):
    if not c:
        raise ValueError(msg)

def digest(b):
    return hashlib.sha256(b).hexdigest()

def rows(b):
    return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))

def key(r):
    return r['id'], r['variante'], r['ferramenta']

def indexed(rs, name):
    d = {key(r):r for r in rs}
    need(len(d)==len(rs), f'Chave repetida: {name}')
    return d

def as_csv(v):
    if v is None: return ''
    if isinstance(v,dict): return json.dumps(v,ensure_ascii=False,sort_keys=True)
    return str(v)

def write_csv(path, rs):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)

def date(s):
    return datetime.fromisoformat(s)

def audit(archive, executor, out):
    raw=archive.read_bytes()
    root=None; data={}; all_members=set()
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as t:
        for m in t:
            p=PurePosixPath(m.name)
            need(not p.is_absolute() and '..' not in p.parts and p.parts,'Caminho inválido')
            need(m.name not in all_members, 'Membro repetido '+m.name)
            all_members.add(m.name)
            root=root or p.parts[0]
            need(p.parts[0]==root,'Mais de uma raiz')
            if m.isdir(): continue
            need(m.isfile() and len(p.parts)>1,'Membro não regular')
            n=str(PurePosixPath(*p.parts[1:]))
            need(n not in data,'Arquivo duplicado')
            data[n]=t.extractfile(m).read()
    need(root.startswith('CE05-C_'),'Raiz inválida')
    hashes={}
    for l in data['SHA256SUMS.txt'].decode().splitlines():
        h,n=l.split('  ',1)
        need(re.fullmatch('[0-9a-f]{64}',h) and n not in hashes,'Manifesto de evidências inválido')
        hashes[n]=h
    need(set(hashes)==set(data)-{'SHA256SUMS.txt'},'Cobertura de hashes divergente')
    for n,h in hashes.items(): need(digest(data[n])==h,'Hash divergente '+n)
    need(digest(executor.read_bytes())==EXECUTOR_SHA,'ZIP executor diferente da entrega original')
    with zipfile.ZipFile(executor) as z:
        for n,ref in [('runner.py','ce05_c.py'),
                      ('ce03_d_congelado.py','ce03_d_congelado.py'),
                      ('manifesto_fontes_congelado.csv','manifesto_fontes_congelado.csv'),
                      ('referencia_ce03_cd.csv','referencia_ce03_cd.csv'),
                      ('referencia_dependencias.txt','referencia_dependencias.txt')]:
            need(data[n]==z.read(ref),'Entrada difere da versão entregue '+n)
    need(digest(data['ce03_d_congelado.py'])==PROP_SHA,'Oráculo alterado')
    need(digest(data['manifesto_fontes_congelado.csv'])==MANIFEST_SHA,'Manifesto alterado')
    need(digest(data['referencia_ce03_cd.csv'])==HIST_SHA,'Histórico alterado')
    load=lambda n: json.loads(data[n])
    meta=load('metadata.json'); summ=load('summary.json')
    need(meta['campaign']=='CE05-C' and meta['commit_local']==meta['commit_referencia']==COMMIT and meta['git_status_tracked']=='','Commit/status informado divergente')
    need(meta['versions']=={'python':'3.12.3','bandit':'1.9.4','flake8':'7.5.0','hypothesis':'6.170.34'},'Versões divergentes')
    need(set(data['pip_freeze.txt'].decode().splitlines())==set(data['referencia_dependencias.txt'].decode().splitlines()),'Dependências divergentes')
    need(meta['complete'] and meta['completed_runs']==224 and meta['error'] is None and meta['source_integrity_after'] and meta['frozen_worker_integrity_after'],'Execução incompleta')
    need(meta['source_hashes_verified']==80 and meta['planned_cases']==56 and meta['planned_runs']==224,'Plano nos metadados diverge')
    need(meta['hypothesis_seed']==20261208 and meta['max_examples']==1000 and meta['kill_after_s']==5,'Configuração alterada')
    mf=rows(data['manifesto_fontes_congelado.csv'])
    need(len(mf)==40 and {r['id'] for r in mf}=={f'{i:02}' for i in range(1,41)},'40 IDs esperados')
    need(data['snapshot/documentacao/manifesto.csv']==data['manifesto_fontes_congelado.csv'],'Manifesto do snapshot diferente')
    srcs={}; expected={}
    for r in mf:
        seed=r['classe_referencia']=='defeito_semeado'
        need(seed==(r['sha256_original']!=r['sha256_lote_inicial']),'Classe de referência incompatível')
        for fd,h in [('originais','sha256_original'),('lote_inicial','sha256_lote_inicial')]:
            n=f"{fd}/{r['arquivo']}"
            srcs[n]=r[h];need(digest(data['snapshot/'+n])==r[h],'Fonte diferente '+n)
        variants=[('mutante','lote_inicial'),('original_referencia','originais')] if seed else [('sem_mutacao','originais')]
        for variant,fd in variants:
            for tool in TOOLS:
                n=f"{fd}/{r['arquivo']}"
                k=('P'+r['id'],variant,tool)
                expected[k]={'id':k[0],'variante':variant,'ferramenta':tool,'arquivo':r['arquivo'],'fonte':n,'sha256':srcs[n],
                             'classe_referencia':r['classe_referencia'],'categoria_defeito':r['categoria_defeito'],
                             'limite_s':60 if tool=='hypothesis' else 30}
    need(len(srcs)==80 and len(expected)==224,'Escopo inválido')
    need(load('source_hashes_before.json')==srcs,'Hashes antes divergentes')
    need(load('source_hashes_after.json')=={'repo':srcs,'snapshot':srcs},'Hashes depois divergentes')
    plan=indexed(rows(data['plano.csv']),'plano')
    results=load('results.json');res=indexed(results,'resultados')
    rcsv=indexed(rows(data['results.csv']),'results.csv')
    ref=indexed(rows(data['referencia_ce03_cd.csv']),'referência CE03')
    compare=indexed(rows(data['comparacao_ce03_ce05_c.csv']),'comparação')
    need(set(plan)==set(res)==set(rcsv)==set(ref)==set(compare)==set(expected),'Cobertura não coincide')
    per=[]; codes=Counter(); finding_details={}; fail_types=Counter(); pyerrors=[]; hypfails=[]
    previous_end=date(meta['start'])
    output=meta['output']; py=meta['python_executable']
    job_names=set()
    for r in results:
        k=key(r); e=expected[k]; tool=r['ferramenta']; hist=ref[k]
        need(all(r[x]==e[x] for x in e),f'Plano/resultado diverge {k}')
        need(all(plan[k][x]==as_csv(e[x]) for x in e),f'Plano CSV diverge {k}')
        need(hist['sha256']==r['sha256'] and hist['arquivo']==r['arquivo'],f'Referência difere {k}')
        need(all(rcsv[k][x]==as_csv(v) for x,v in r.items()),f'Results CSV diverge {k}')
        job=f"jobs/{tool}/{r['id']}/{r['variante']}"
        job_names.add(job)
        need(r['evidencia']==job and load(job+'/result.json')==r, f'Registro individual diferente {k}')
        rawstdout=data[job+'/stdout.log']; rawstderr=data[job+'/stderr.log']
        so=rawstdout.decode(errors='replace'); se=rawstderr.decode(errors='replace')
        need(len(rawstdout)==r['stdout_bytes'] and len(rawstderr)==r['stderr_bytes'],f'Tamanho de logs diferente {k}')
        source=f"{output}/snapshot/{r['fonte']}"
        base={'python':[py,source],
              'bandit':[py,'-m','bandit','-f','json',source],
              'flake8':[py,'-m','flake8','--isolated','--format=default',source],
              'hypothesis':[py,f'{output}/ce03_d_congelado.py','--worker',str(int(r['id'][1:])),source,f'{output}/{job}/worker.json']}[tool]
        argv=['/usr/bin/time','-f','wall_s=%e\nuser_s=%U\nsystem_s=%S\nmax_rss_kib=%M','-o',
             f'{output}/{job}/time.txt','/usr/bin/timeout','--signal=TERM','--kill-after=5s',f"{e['limite_s']}s",*base]
        need(load(job+'/command.json')=={'argv':argv,'cwd':f'{output}/snapshot','timeout_s':e['limite_s']},f'Comando divergente {k}')
        need(shlex.split(data[job+'/command.txt'].decode())==argv,f'Comando textual divergente {k}')
        metrics={}
        for l in data[job+'/time.txt'].decode().splitlines():
            a,sep,b=l.partition('=')
            if sep and a in ('wall_s','user_s','system_s','max_rss_kib'):
                metrics[a]=int(b) if a=='max_rss_kib' else float(b)
        need(len(metrics)==4 and all(r[x]==metrics[x] and metrics[x]>=0 for x in metrics),f'Recursos divergentes {k}')
        start,end=date(r['start_utc']),date(r['end_utc'])
        need(previous_end<=start<=end<=date(meta['end']),f'Cronologia incompatível {k}')
        previous_end=end
        need(0<=r['controller_wall_s']<=e['limite_s']+5, f'Tempo fora do limite {k}')
        need(abs((end-start).total_seconds()-r['controller_wall_s'])<.1,f'Relógios inconsistentes {k}')
        n=None; calls=None; witness=None; finding_detail=''
        rc=r['exit_code']
        if tool=='python':
            if rc==0: status='EXECUCAO_SEM_EXCECAO'
            elif rc==1 and 'Traceback (most recent call last):' in se:
                status='ERRO_EXECUCAO'; last=se.strip().splitlines()[-1]
                pyerrors.append((r['id'],r['variante'],last)); finding_detail=last
            else: raise ValueError(f'Execução CPython anormal {k}')
        elif tool=='bandit':
            band=json.loads(so)
            need(not band['errors'] and set(band['metrics'])=={source,'_totals'},f'Bandit análise incompleta {k}')
            n=len(band['results'])
            need(rc==(1 if n else 0),f'Bandit código saída incoerente {k}')
            status='FINDINGS' if n else 'NO_FINDINGS'
        elif tool=='flake8':
            need(not se.strip(),f'Flake8 stderr inesperado {k}')
            details=[]
            for l in so.splitlines():
                if not l.strip():continue
                m=re.fullmatch(re.escape(source)+r':(\d+):(\d+): ([A-Z][0-9]+) (.*)',l)
                need(m is not None,f'Flake8 linha inválida {k}')
                details.append(m.groups());codes[m[3]]+=1
            n=len(details);finding_details[k]=details
            need(rc==(1 if n else 0),f'Flake8 código saída incoerente {k}')
            status='FINDINGS' if n else 'NO_FINDINGS'
            finding_detail=' | '.join(':'.join(x) for x in details)
        else:
            w=load(job+'/worker.json');calls=w['chamadas'];witness=w['contraexemplo']
            need(type(calls) is int and calls>0 and rc in (0,1),f'Worker inconclusivo ou inválido {k}')
            status='PASS' if rc==0 else 'FAIL'
            need(w['status']==status,f'Worker status incoerente {k}')
            if status=='FAIL':
                need(isinstance(witness,dict) and isinstance(witness['entradas'],list) and witness['tipo'] in se,f'Testemunha sem log {k}')
                fail_types[witness['tipo']]+=1;hypfails.append((r['id'],r['variante'],witness))
            else: need(witness is None,f'Testemunha espúria {k}')
        need((status,n,calls,witness)==(r['status'],r['quantidade_achados'],r['chamadas'],r['contraexemplo']),f'Classificação não corresponde ao log {k}')
        need(str(rc)==hist['codigo_saida'],f'Código de saída histórico diverge {k}')
        old_n=int(hist['quantidade_achados']) if hist['quantidade_achados'] else None
        matched=(status==hist['status'] and n==old_n)
        calls_equal=(calls==int(hist['chamadas'])) if tool=='hypothesis' else None
        wit_equal=(json.dumps(witness,sort_keys=True)==json.dumps(ast.literal_eval(hist['contraexemplo']),sort_keys=True)) if tool=='hypothesis' and status=='FAIL' else None
        # Check controller's supplied comparison independently.
        c=compare[k]
        need(c['status_historico']==hist['status'] and c['status_ce05_c']==status and
             c['comparacao']==('IGUAL' if matched else 'DIVERGENTE_REVISAR') and
             c['achados_historicos']==as_csv(old_n) and c['achados_ce05_c']==as_csv(n) and
             c['status_igual']==as_csv(status==hist['status']) and c['achados_iguais']==as_csv(n==old_n) and
             c['chamadas_historicas']==hist['chamadas'] and c['chamadas_ce05_c']==as_csv(calls) and
             c['contraexemplo_igual']==as_csv(wit_equal),f'Comparação declarada diverge {k}')
        per.append(dict(id=r['id'],variante=r['variante'],ferramenta=tool,arquivo=r['arquivo'],sha256=r['sha256'],
                        status_historico=hist['status'],status_auditado=status,status_achados_iguais=matched,
                        codigo_saida=rc,achados=n,chamadas=calls,chamadas_iguais=calls_equal,
                        contraexemplo_igual=wit_equal,contraexemplo=json.dumps(witness,ensure_ascii=False) if witness else '',
                        detalhe=finding_detail,tempo_historico_s=float(hist['duracao_s']),
                        tempo_controlador_s=r['controller_wall_s'],gnu_time_s=r['wall_s'],rss_kib=r['max_rss_kib'],evidencia=job))
    need({str(PurePosixPath(n).parent) for n in data if n.startswith('jobs/') and n.endswith('/result.json')}==job_names,'Resultados adicionais não previstos')
    for n in (r['id'] for r in mf if r['classe_referencia']=='defeito_semeado'):
        a=('P'+n,'mutante','flake8');b=('P'+n,'original_referencia','flake8')
        need(finding_details[a]==finding_details[b],f'Alarmes Flake8 diferem no par {n}')
    tools={}
    for tool in TOOLS:
        a=[x for x in per if x['ferramenta']==tool]; old=[ref[key(x)] for x in a]
        stat=Counter(x['status_auditado'] for x in a); matches=sum(x['status_achados_iguais'] for x in a)
        t=[x['tempo_controlador_s'] for x in a];old_t=[float(x['duracao_s']) for x in old]
        s={'n':len(a),'status':dict(stat),'historical_matches':matches,'historical_divergences':len(a)-matches,
           'achados':sum(x['achados'] or 0 for x in a) if tool in ('bandit','flake8') else None,
           'chamadas':sum(x['chamadas'] or 0 for x in a) if tool=='hypothesis' else None,
           'controller_total_s':round(sum(t),6),'controller_media_s':round(statistics.mean(t),6),
           'controller_max_s':max(t),'gnu_time_total_s':round(sum(x['gnu_time_s'] for x in a),6),
           'rss_max_kib':max(x['rss_kib'] for x in a),'historical_total_s':round(sum(old_t),6),
           'historical_rss_max_kib':max(int(x['rss_kib']) for x in old if x['rss_kib'])}
        v=summ['by_tool'][tool]
        need(v['n']==s['n'] and v['status']==s['status'] and v['historical_matches']==matches and
             v['historical_divergences']==s['historical_divergences'] and v['findings']==s['achados'] and
             v['property_calls']==s['chamadas'] and abs(v['controller_wall_total_s']-s['controller_total_s'])<1e-6 and
             abs(v['wall_total_s']-s['gnu_time_total_s'])<1e-6 and v['max_rss_kib']==s['rss_max_kib'] and
             v['infrastructure_or_timeout_n']==0,f'Resumo declarado não corresponde ao log: {tool}')
        tools[tool]=s
    hyp=[p for p in per if p['ferramenta']=='hypothesis']
    report={'campaign':'CE05-C','archive':archive.name,'archive_sha256':digest(raw),
            'manifest_hashes_verified':len(hashes),'archive_files':len(data),'source_hashes_verified':len(srcs),
            'same_executor_and_inputs':True,'commit_reported':meta['commit_local'],'versions_reported':meta['versions'],
            'dependencies_identical_to_reference':True, 'platform_reported':meta['platform'],
            'start_utc':meta['start'],'end_utc':meta['end'],'controller_duration_s_reported':summ['duration_controller_s'],
            'completed_runs':len(per),'historical_matches':sum(x['status_achados_iguais'] for x in per),
            'historical_divergences':sum(not x['status_achados_iguais'] for x in per),
            'hypothesis_call_counts_equal_n':sum(x['chamadas_iguais'] for x in hyp),
            'hypothesis_witnesses_equal_n':sum(x['contraexemplo_igual'] is True for x in hyp),
            'hypothesis_witnesses_total':len(hypfails),'hypothesis_fail_types':dict(fail_types),
            'hypothesis_fail_ids':[{'id':i,'variante':v,'testemunha':w} for i,v,w in hypfails],
            'python_exceptions':[{'id':i,'variante':v,'exception':s} for i,v,s in pyerrors],
            'flake8_codes':dict(codes),'flake8_paired_diagnostics_identical':True,'by_tool':tools,
            'no_timeout_or_tool_error':True,'result':'PASS',
            'scope':'Auditoria documental e de integridade dos resultados recebidos; não é nova execução independente das ferramentas.'}
    need(report['historical_matches']==224 and report['hypothesis_call_counts_equal_n']==56 and report['hypothesis_witnesses_equal_n']==18,'Há divergências que devem ser investigadas')
    need(summ['complete'] and summ['historical_matches']==224 and summ['historical_divergences']==0,'Resumo global incoerente')
    out.mkdir(parents=True,exist_ok=True)
    (out/'resumo_auditoria_ce05_c.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    write_csv(out/'matriz_auditoria_ce05_c.csv',per)
    write_csv(out/'custos_ce05_c.csv',[{'ferramenta':t,**{k:v for k,v in tools[t].items() if k!='status'}} for t in TOOLS])
    print(json.dumps({k:v for k,v in report.items() if k!='hypothesis_fail_ids'},indent=2,ensure_ascii=False))
    return report

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('archive',type=Path);parser.add_argument('executor',type=Path)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    audit(args.archive,args.executor,args.out)
