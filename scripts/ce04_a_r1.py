#!/usr/bin/env python3
"""CE04-A: read-only audit of existing evidence; outputs outside audited tree."""
import argparse,csv,hashlib,json,re,os
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter

def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def writecsv(p,rows,fields):
    with p.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,default=Path.cwd()); a=ap.parse_args(); root=a.root.resolve()
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'); out=root/'consolidado'/('CE04-A-R1_'+stamp); out.mkdir(parents=True)
    issues=[]; base=[]; refs=[]; manifests=[]; covered=set(); inventory=[]
    def issue(kind,path,detail): issues.append(dict(tipo=kind,arquivo=str(path),detalhe=detail))
    def rel(p): return str(p.relative_to(root))
    def check(p,expected):
        if not p.is_relative_to(root): return 'FORA_RAIZ',''
        if not p.is_file(): return 'AUSENTE',''
        try: actual=sha(p)
        except OSError as e: return 'ERRO_LEITURA',str(e)
        return ('OK' if actual==expected.lower() else 'DIVERGENTE'),actual
    mf=root/'documentacao/manifesto.csv'
    with mf.open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
    if len(rows)!=40 or {r['id'] for r in rows}!={f'{i:02d}' for i in range(1,41)}: issue('MANIFESTO_BASE',mf,'Esperados 40 IDs distintos 01-40')
    for r in rows:
        for folder,key in [('originais','sha256_original'),('lote_inicial','sha256_lote_inicial')]:
            p=(root/folder/r['arquivo']).resolve(); status,actual=check(p,r[key]); base.append(dict(id=r['id'],variante=folder,arquivo=str(p),esperado=r[key],obtido=actual,status=status))
            if status=='OK': covered.add(p)
            else: issue(status,p,'Manifesto base')
        equal=r['sha256_original']==r['sha256_lote_inicial']; cls=r['classe_referencia']
        if cls not in ('sem_mutacao','defeito_semeado') or equal!=(cls=='sem_mutacao'): issue('CLASSE',r['arquivo'],cls)
    if Counter(r['classe_referencia'] for r in rows)!=Counter({'sem_mutacao':24,'defeito_semeado':16}): issue('CLASSES',mf,'Distribuicao diferente de 24/16')
    for folder in ('originais','lote_inicial'):
        expected={r['arquivo'] for r in rows}; actual={p.name for p in (root/folder).glob('*.py')}
        for name in sorted(actual-expected): issue('BASE_EXTRA',root/folder/name,'Nao consta no manifesto')
    # Only historical checksum lists; exclude generated CE04 outputs and environments.
    excluded={'.git','.venv','__pycache__','consolidado','.pytest_cache','.hypothesis'}
    files=[]
    for directory,dirs,names in os.walk(root,followlinks=False):
        dirs[:]=sorted(d for d in dirs if d not in excluded and not (Path(directory)/d).is_symlink())
        files.extend(Path(directory)/n for n in sorted(names) if not (Path(directory)/n).is_symlink())
    pattern=re.compile(r'^([0-9a-fA-F]{64}) [ *](.+)$')
    for m in files:
        if not (m.name.lower().endswith(('.txt','.sha256','.sha256sum')) and ('sha256' in m.name.lower() or m.name.lower().startswith('sha256sums'))): continue
        try: lines=m.read_text(encoding='utf-8-sig').splitlines()
        except (OSError,UnicodeError) as e: issue('MANIFESTO_ILEGIVEL',m,str(e)); continue
        parsed=[pattern.fullmatch(l) for l in lines if l.strip()]
        if not parsed or not any(parsed): continue
        counts=Counter()
        for match in parsed:
            if not match: counts['LINHA_INVALIDA']+=1; issue('LINHA_INVALIDA',m,'Linha nao reconhecida'); continue
            expected,name=match.groups(); raw=Path(name); p=(m.parent/raw).resolve() if not raw.is_absolute() else raw.resolve()
            # Resolve both historical conventions without accepting ambiguous matches.
            candidates=list(dict.fromkeys([p, (root/raw).resolve()])) if not raw.is_absolute() else [p]
            existing=[q for q in candidates if q.is_relative_to(root) and q.is_file()]
            if len(existing)>1:
                status,actual='CAMINHO_AMBIGUO',''
            elif len(existing)==1:
                p=existing[0]; status,actual=check(p,expected)
            else:
                status,actual=check(p,expected)
            counts[status]+=1
            refs.append(dict(manifesto=rel(m),referencia=name,arquivo=str(p),esperado=expected,obtido=actual,status=status))
            if status=='OK': covered.add(p)
            else: issue(status,m,name)
        manifests.append(dict(manifesto=rel(m),entradas=sum(counts.values()),status='OK' if set(counts)=={'OK'} else 'PENDENTE',detalhes=json.dumps(counts,sort_keys=True)))
    for p in files:
        try: inventory.append(dict(arquivo=rel(p),bytes=p.stat().st_size,sha256=sha(p),cobertura='CONFIRMADO' if p.resolve() in covered else 'NOVA_REFERENCIA'))
        except OSError as e: issue('ERRO_LEITURA',p,str(e))
    campaigns={}
    for suffix in ('c','d','e','e2','e3','f'):
        dirs=sorted((root/'resultados').glob('CE03-'+suffix.upper()+'_*')); campaigns[suffix]=[]
        for d in dirs:
            required=[f'resultados_ce03_{suffix}.csv',f'resumo_ce03_{suffix}.json',f'diagnosticos_ce03_{suffix}.txt']
            if suffix!='c': required.append(f'resultados_ce03_{suffix}.json')
            missing=[n for n in required if not (d/n).is_file()]; campaigns[suffix].append(dict(diretorio=rel(d),ausentes=missing))
            for n in missing: issue('EVIDENCIA_AUSENTE',d/n,'Campanha CE03')
        if not dirs: issue('CAMPANHA_AUSENTE',suffix,'Diretorio nao localizado')
    writecsv(out/'auditoria_base.csv',base,['id','variante','arquivo','esperado','obtido','status'])
    writecsv(out/'auditoria_manifestos.csv',manifests,['manifesto','entradas','status','detalhes'])
    writecsv(out/'auditoria_referencias.csv',refs,['manifesto','referencia','arquivo','esperado','obtido','status'])
    writecsv(out/'inventario_global.csv',inventory,['arquivo','bytes','sha256','cobertura'])
    writecsv(out/'pendencias_ce04_a_r1.csv',issues,['tipo','arquivo','detalhe'])
    (out/'SHA256SUMS.txt').write_text(''.join(f"{r['sha256']}  {r['arquivo']}\n" for r in inventory),encoding='utf-8')
    summary=dict(etapa='CE04-A-R1',raiz=str(root),base=dict(Counter(r['status'] for r in base)),classes=dict(Counter(r['classe_referencia'] for r in rows)),manifestos=dict(Counter(r['status'] for r in manifests)),referencias=dict(Counter(r['status'] for r in refs)),inventario=dict(Counter(r['cobertura'] for r in inventory)),campanhas=campaigns,pendencias=dict(Counter(r['tipo'] for r in issues)),status='PENDENTE' if issues else 'OK',exclusoes=sorted(excluded),novas_execucoes=False)
    (out/'resumo_ce04_a_r1.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf-8'); print(json.dumps(summary,indent=2,ensure_ascii=False)); print('DIRETORIO_FINAL='+str(out)); return 2 if issues else 0
if __name__=='__main__': raise SystemExit(main())
