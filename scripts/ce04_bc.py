#!/usr/bin/env python3
"""CE04-B/C: consolidação sem novas execuções; Python stdlib."""
import csv, json, hashlib, shutil, sys
from pathlib import Path
from collections import Counter
from datetime import datetime, timezone

def read(p):
    with p.open(encoding='utf-8-sig', newline='') as f: return list(csv.DictReader(f))
def dump(p,x): p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def write(p,rows):
    with p.open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r))); w.writeheader(); w.writerows(rows)
def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def pid(x): return 'P'+str(x).removeprefix('P').zfill(2)
def require(ok,msg):
    if not ok: raise ValueError(msg)
RUNS={'c':'183131671959','d':'191927195465','e':'194652380859','e2':'202621629903','e3':'220229139543','f':'222053235299'}
COUNTS={'c':168,'d':56,'e':26,'e2':18,'e3':18,'f':52}

def consolidate(root, paths, out, fixture=False):
    m=read(paths['manifesto']); require(len(m)==40 and len({pid(r['id']) for r in m})==40,'Manifesto inválido')
    seeded={pid(r['id']) for r in m if r['classe_referencia']=='defeito_semeado'}
    require(len(seeded)==16,'Esperados 16 semeados')
    if not fixture:
        for r in m:
            for folder,key in [('originais','sha256_original'),('lote_inicial','sha256_lote_inicial')]:
                require(sha(root/folder/r['arquivo'])==r[key],f'Hash base: {r["arquivo"]}')
    data={k:read(paths[k]) for k in RUNS}
    for k,rows in data.items(): require(len(rows)==COUNTS[k],f'Contagem {k}')
    base={pid(r['id']):r for r in m}; allids=set(base)
    for k in ['c','d']:
        keys=[]
        for r in data[k]:
            i=r['id']; v=r['variante']; b=base[i]; h=b['sha256_original' if v=='original_referencia' else 'sha256_lote_inicial']; require(r['sha256_programa' if k=='c' else 'sha256']==h,f'Hash {k} {i} {v}'); keys.append((i,v,r.get('ferramenta','')))
        require(len(set(keys))==len(keys),f'Duplicatas {k}')
    ce02=read(paths['ce02']); ce02idx={Path(r['arquivo']).name:r for r in ce02}; require(len(ce02idx)==40,'CE02 incompleta')
    historical=read(paths['historico']); hist={pid(r['id']):r for r in historical}
    repro=read(paths['repro']); rep={pid(r['id']):r for r in repro}
    # A classificação dos 16 casos é uma síntese revisada das campanhas históricas,
    # não inferida por mera ocorrência de palavras em logs. Evidências são indexadas.
    inventory=read(paths['inventario']); files=[r['arquivo'] for r in inventory]
    formal={}; attempts=[]
    for k in ['e','e2','e3']:
        for r in data[k]:
            key=(r['id'],r['variante']); require(key not in { (a['id'],a['variante']) for a in attempts if a['campanha']==k},f'Duplicata {k} {key}')
            if r['variante']=='sem_mutacao': require(r['sha256_base']==base[r['id']]['sha256_original'],f'Hash formal {key}')
            formal[key]=(k,r); attempts.append({'campanha':k,**r})
    fjson=json.loads(paths['fjson'].read_text()); fhash={(r['id'],r['variante']):r['sha256'] for r in fjson}
    require(len(fhash)==7,'Variantes F')
    for (i,v),(k,r) in formal.items():
        if v=='corrigido_proposto': require(r['sha256_base']==fhash[(i,'corrigido')],f'Hash correção {i}')
    rows=[]; pending=[]
    for i in sorted(allids):
        b=base[i]; v='mutante' if i in seeded else 'sem_mutacao'; c={r['ferramenta']:r for r in data['c'] if r['id']==i and r['variante']==v}; d=next(r for r in data['d'] if r['id']==i and r['variante']==v); z=ce02idx[b['arquivo']]; require(z['sha256_programa']==b['sha256_lote_inicial'],f'Hash CE02 {i}')
        evidence=[p for p in files if p.startswith('resultados/esbmc/instrumentados/'+i[1:]+'/')]
        if i in seeded:
            status='DEFEITO_SEMEADO_DETECTADO'; stage='historico_revisado'; prop='Consultar modelos e logs históricos'; domain='Específico do modelo histórico'; original='OBRIGACOES_COMPOSICIONAIS' if i=='P31' else 'SUCCESS'; raw='FAIL'; validation='REVISADO_HISTORICO'
            if i in rep: require(rep[i]['contraexemplo_reproduzido'].lower()=='true',f'Reprodução {i}'); validation='CG01-C4B_CONFIRMADO'
            elif not any('validacao_contraexemplo' in p for p in evidence): pending.append({'id':i,'motivo':'Localizar evidência de reprodução histórica'})
            if not evidence: pending.append({'id':i,'motivo':'Diretório histórico não localizado'})
        else:
            stage,r=formal[(i,v)]; raw=r['status']; original=raw; status={'SUCCESS':'PROPRIEDADE_SATISFEITA','FAIL':'VIOLACAO_ADICIONAL'}.get(raw,'INCONCLUSIVO'); prop=r.get('propriedade',r.get('propriedade_anterior','')); domain=r['dominio']; evidence=[r['evidencias']]; validation='CE03-F' if i in {'P21','P23'} else 'NAO_APLICAVEL'
        ft=[r for r in data['f'] if r['id']==i and r['variante']=='corrigido']; corr=formal.get((i,'corrigido_proposto'))
        rows.append({'id':i,'arquivo':b['arquivo'],'classe':b['classe_referencia'],'categoria':b['categoria_defeito'],'sha256_original':b['sha256_original'],'sha256_lote':b['sha256_lote_inicial'],'variante_avaliada':v,'cpython':c['python']['status'],'bandit':c['bandit']['status'],'bandit_achados':c['bandit']['quantidade_achados'],'flake8':c['flake8']['status'],'flake8_achados':c['flake8']['quantidade_achados'],'hypothesis':d['status'],'hypothesis_contraexemplo':d['contraexemplo'],'ce02':z['classificacao_revisada'],'formal_etapa':stage,'formal_status_bruto':raw,'formal_original':original,'formal_classificacao':status,'propriedade':prop,'dominio':domain,'reproducao':validation,'formal_corrigido':corr[1]['status'] if corr else 'NAO_AVALIADO','regressao_corrigido_pass':sum(r['status']=='PASS' for r in ft),'regressao_corrigido_total':len(ft),'sha256_corrigido':fhash.get((i,'corrigido'),''),'evidencias_formais_json':json.dumps(evidence,ensure_ascii=False),'evidencias_ce03_c':c['python']['diretorio_evidencias']})
    metrics={'programas':len(rows),'semeados':len(seeded),'casos_distintos':len({r[k] for r in m for k in ['sha256_original','sha256_lote_inicial']}),'campanhas':{k:{'total':len(v),'status':dict(Counter(r['status'] for r in v))} for k,v in data.items()},'formal_por_programa':dict(Counter(r['formal_classificacao'] for r in rows)),'ce02':dict(Counter(r['ce02'] for r in rows)),'deteccao_semeados':{'cpython':sum(r['cpython']=='ERRO_EXECUCAO' for r in rows if r['id'] in seeded),'hypothesis':sum(r['hypothesis']=='FAIL' for r in rows if r['id'] in seeded),'esbmc_instrumentado_sintese_historica':len(seeded)},'pendencias':len(pending),'historico_classificacao':'Síntese revisada; não é nova validação automática dos logs','fixture':fixture}
    out.mkdir(parents=True,exist_ok=False); write(out/'matriz_rastreabilidade.csv',rows); write(out/'tentativas_formais.csv',attempts); write(out/'resultados_globais.csv',[{'campanha':k,**r} for k,v in data.items() for r in v]); dump(out/'metricas_experimentais.json',metrics); dump(out/'pendencias_ce04_bc.json',pending); dump(out/'fontes.json',{k:{'arquivo':str(p),'sha256':sha(p)} for k,p in paths.items()}); shutil.copyfile(__file__,out/'script_executado.py'); (out/'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.name}\n' for p in sorted(out.iterdir()) if p.is_file())); print(json.dumps(metrics,ensure_ascii=False,indent=2))

def main():
    root=Path.cwd(); paths={k:root/'resultados'/f'CE03-{k.upper()}_20261208T{t}Z'/f'resultados_ce03_{k}.csv' for k,t in RUNS.items()}; paths.update(manifesto=root/'documentacao/manifesto.csv',ce02=root/'resultados/esbmc/analises/CE02_20261121T223048299538Z_POS/classificacao_revisada.csv',historico=root/'resultados/consolidacao_global/CG01-C4A-R1_20261207T154807842429010Z/matriz_cg01_c4a.csv',repro=root/'resultados/consolidacao_global/CG01-C4B_20261207T164344727494710Z/matriz_cg01_c4b.csv',fjson=paths['f'].with_suffix('.json'))
    audits=sorted((root/'consolidado').glob('CE04-A-R1_*')); require(bool(audits),'Auditoria R1 ausente'); audit=audits[-1]; require(json.loads((audit/'resumo_ce04_a_r1.json').read_text())['status']=='OK','Auditoria R1 não aprovada'); paths['inventario']=audit/'inventario_global.csv'; paths['auditoria']=audit/'resumo_ce04_a_r1.json'
    for k,p in paths.items(): require(p.is_file(),f'Fonte ausente: {k}: {p}')
    consolidate(root,paths,root/'consolidado'/('CE04-BC_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')))
if __name__=='__main__': main()
