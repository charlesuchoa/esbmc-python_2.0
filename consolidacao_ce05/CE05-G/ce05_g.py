#!/usr/bin/env python3
"""Formal CE05-G evaluation from the already-audited CE05-F3 matrix. Read only."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path
import statistics
import zipfile

F3_SHA='eabd65f6772b8acb461d4abec7180c083b418b0f831c059f21d80cd1d3990db8'
STATUSES=('KILLED','SURVIVED','INCONCLUSIVE','TOOL_ERROR','TIMEOUT','APPLY_ERROR','INVALID_MUTANT','NO_CHANGE')
def sha(b): return hashlib.sha256(b).hexdigest()
def need(c,m):
    if not c: raise ValueError(m)
def rows(b): return list(csv.DictReader(io.StringIO(b.decode('utf-8-sig'))))
def csv_out(path,rs):
    with path.open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rs[0]));w.writeheader();w.writerows(rs)
def pct(n,d): return 100*n/d if d else None
def calc(a):
    e=[x for x in a if x['eligible']=='True'];c=Counter(x['status'] for x in e)
    k,s=c['KILLED'],c['SURVIVED'];n=len(e);z=k+s
    return dict(generated=len(a),eligible=n,excluded_baseline_fail=len(a)-n,
                **{x.lower():c[x] for x in STATUSES},conclusive=z,unresolved=n-z,
                ms_conclusive_pct=pct(k,z),detected_all_eligible_pct=pct(k,n),conclusive_pct=pct(z,n))
def compare(a,b):
    for k,v in a.items():
        if k.endswith('_pct'):
            need((v is None and b[k] in ('',None)) or (v is not None and abs(v-float(b[k]))<1e-7),f'Percentual divergente {k}: {v}/{b[k]}')
        else: need(int(v)==int(b[k]),f'Contagem divergente {k}: {v}/{b[k]}')
def make_charts(out,programs,total):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False,'font.family':'DejaVu Sans'})
    colors=['#1b7f5a','#526781','#c78d28','#a23b45']
    labels=['Detectados','Sobreviventes','Inconclusivos','Erro de ferramenta']
    counts=[total['killed'],total['survived'],total['inconclusive'],total['tool_error']]
    fig,ax=plt.subplots(figsize=(9.2,4.2))
    b=ax.barh(labels[::-1],counts[::-1],color=colors[::-1],height=.62)
    for bar,n in zip(b,counts[::-1]):
        ax.text(n+max(counts)*.018,bar.get_y()+bar.get_height()/2,
                f'{n:,}'.replace(',','.')+'  ('+f'{100*n/total["eligible"]:.2f}'.replace('.',',')+'%)',va='center',fontsize=11)
    ax.set_xlim(0,max(counts)*1.27);ax.set_xlabel('Número de mutantes elegíveis (n = 4.141)')
    ax.set_title('CE05-G — classificação dos mutantes automáticos',loc='left',fontweight='bold',pad=15)
    ax.grid(axis='x',alpha=.2);ax.set_axisbelow(True)
    fig.tight_layout();fig.savefig(out/'fig_ce05_g_distribuicao.png',dpi=180,bbox_inches='tight');plt.close(fig)
    p=[x for x in programs if x['eligible']>0]; ids=[x['program'] for x in p]
    fig,ax=plt.subplots(figsize=(12.4,5.6))
    xx=range(len(p));ax.bar(xx,[x['ms_conclusive_pct'] for x in p],color='#32668f',width=.77,label='Detectados / conclusivos')
    ax.scatter(xx,[x['detected_all_eligible_pct'] for x in p],s=16,color='#c06f21',label='Detectados / elegíveis',zorder=4)
    ax.axhline(total['ms_conclusive_pct'],ls='--',color='#34495e',lw=1.2,label='Escore global condicionado (17,32%)')
    ax.set_xticks(list(xx),ids,rotation=75,ha='right',fontsize=9);ax.set_ylim(0,100);ax.yaxis.set_major_formatter(PercentFormatter(100))
    ax.set_ylabel('Percentual');ax.set_title('CE05-G — discriminação dos oráculos por programa',loc='left',fontweight='bold',pad=14)
    ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True);ax.legend(loc='upper right',frameon=False,fontsize=10)
    fig.text(.02,.015,'38 programas com linha de base aprovada; P21 e P23 excluídos. Denominadores diferentes, sem inferência de equivalência.',fontsize=9)
    fig.tight_layout(rect=(0,.045,1,1));fig.savefig(out/'fig_ce05_g_por_programa.png',dpi=180,bbox_inches='tight');plt.close(fig)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('f3_zip',type=Path);ap.add_argument('c_summary',type=Path)
    ap.add_argument('--out',required=True,type=Path);ap.add_argument('--charts',action='store_true')
    ar=ap.parse_args(); blob=ar.f3_zip.read_bytes();need(sha(blob)==F3_SHA,'Pacote F3 diferente')
    with zipfile.ZipFile(io.BytesIO(blob)) as f:
        need(f.testzip() is None,'CRC F3 inválido')
        need(len(f.namelist())==len(set(f.namelist())),'Duplicata')
        d={n:f.read(n) for n in f.namelist()}
    expected={}
    for line in d['SHA256SUMS.txt'].decode().splitlines():
        h,n=line.split(maxsplit=1);expected[n.strip().lstrip('*')]=h
    need(set(expected)==set(d)-{'SHA256SUMS.txt'},'Cobertura manifesto F3')
    for n,h in expected.items():need(sha(d[n])==h,'Hash F3: '+n)
    r=rows(d['matriz_mutantes_ce05_f3.csv']);f3=json.loads(d['resumo_ce05_f3.json'])
    c=json.loads(ar.c_summary.read_text(encoding='utf-8'))
    need(c['campaign']=='CE05-C' and c['result']=='PASS' and c['historical_matches']==224 and c['source_hashes_verified']==80,'CE05-C não aprovada')
    need(c['commit_reported']==f3['commit'],'Commits diferentes')
    need(len(r)==len({x['job_id'] for x in r})==4389,'Candidatos repetidos ou incompletos')
    need(len({x['program'] for x in r})==40,'Escopo diferente')
    for x in r:
        need(x['eligible'] in ('True','False'),'Elegibilidade inválida')
        if x['eligible']=='True': need(x['baseline_status']=='PASS' and x['status'] in STATUSES,'Resultado elegível inválido')
        else:need(x['baseline_status']=='FAIL' and x['status']=='EXCLUDED_BASELINE_FAIL','Exclusão inválida')
    total=calc(r);compare(total,f3['metrics'])
    inc=[x for x in r if x['status']=='INCONCLUSIVE'];need(all(json.loads(x['traceback_exception_types'])==['TypeError'] for x in inc),'Tipos inconclusivos divergentes')
    te=[x for x in r if x['status']=='TOOL_ERROR'];need(len(te)==1 and te[0]['program']=='P37','Erro de ferramenta divergente')
    programs=[];operators=[];batches=[]
    oldp={x['program']:x for x in rows(d['metricas_por_programa.csv'])}
    oldo={x['operator']:x for x in rows(d['metricas_por_operador.csv'])}
    for p in sorted({x['program'] for x in r}):
        a=[x for x in r if x['program']==p];t=calc(a);compare(t,oldp[p]);programs.append({'program':p,'file':a[0]['file'],'baseline_status':a[0]['baseline_status'],**t})
    for p in sorted({x['operator'] for x in r}):
        a=[x for x in r if x['operator']==p];t=calc(a);compare(t,oldo[p]);operators.append({'operator':p,**t})
    for p in ('CE05-F0','CE05-F1','CE05-F2'):
        a=[x for x in r if x['campaign']==p];batches.append({'campaign':p,'scope':'candidatos excluídos' if p=='CE05-F0' else 'mutantes processados',**calc(a)})
    eligible=[p for p in programs if p['eligible']]
    vals=[p['ms_conclusive_pct'] for p in eligible]
    need(len(eligible)==38 and all(p['killed']>0 for p in eligible),'Distribuição por programa divergente')
    excluded=[p for p in programs if not p['eligible']]
    need({p['program'] for p in excluded}=={'P21','P23'} and sum(p['generated'] for p in excluded)==248,'Exclusões divergentes')
    calls=sum(int(x['worker_calls'] or 0) for x in r if x['eligible']=='True')
    need(calls==f3['mutant_worker_calls_recorded'],'Chamadas divergentes')
    report={'campaign':'CE05-G','status':'CONCLUIDA','scope':'Avaliação da capacidade discriminante das propriedades congeladas do Hypothesis; não é uma nova execução nem escore híbrido.',
            'f3_archive_sha256':sha(blob),'f3_matrix_sha256':sha(d['matriz_mutantes_ce05_f3.csv']),
            'f3_manifest_verified':len(expected),'f0_f1_f2_archive_sha256':f3['input_sha256'],
            'ce05_c_audit_sha256':sha(ar.c_summary.read_bytes()),'ce05_c_archive_sha256':c['archive_sha256'],
            'commit':f3['commit'],'frozen_worker_sha256':f3['frozen_worker_sha256'],
            'metrics':total,'batches':batches,'excluded_programs':[{k:p[k] for k in ('program','generated','baseline_status')} for p in excluded],
            'programs_with_kills':len(eligible),'operator_count':len(operators),'macro_mean_ms_pct':statistics.mean(vals),
            'median_program_ms_pct':statistics.median(vals),
            'highest_program':max(eligible,key=lambda x:x['ms_conclusive_pct']),
            'lowest_program':min(eligible,key=lambda x:x['ms_conclusive_pct']),
            'typeerror_inconclusive':len(inc),'tool_error':{k:te[0][k] for k in ('program','job_id','operator','type_error_message')},
            'mutant_worker_calls':calls,'controller_duration_s':sum(f3['duration_s'].values()),
            'manual_reference_ce05_c':{'seeded_mutants_hypothesis_fail':16,'paired_originals_hypothesis_pass':16,'non_mutated_hypothesis_fail':2},
            'limitations':['A CE05-F/G mede Hypothesis, sem avaliação automática de todos os mutantes por ESBMC, Bandit ou Flake8.',
                           'Não comparar diretamente 16/16 mutações manuais com o escore automático: universo e mecanismo de seleção distintos.',
                           'Sobreviventes incluem possíveis mutantes equivalentes; equivalência não foi determinada.',
                           'Excluir P21/P23 evita atribuir às novas mutações violações já presentes, mas restringe o universo.',
                           '619 resultados não conclusivos permanecem no denominador de todos os elegíveis; não reclassificados.',
                           'Testes e oráculos são do próprio pesquisador; congelamento reduz ajuste posterior, não garante avaliação independente.']}
    out=ar.out;out.mkdir(parents=True,exist_ok=True)
    (out/'resumo_ce05_g.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    csv_out(out/'metricas_ce05_g_por_programa.csv',programs);csv_out(out/'metricas_ce05_g_por_operador.csv',operators);csv_out(out/'metricas_ce05_g_por_lote.csv',batches)
    if ar.charts:make_charts(out,programs,total)
    print(json.dumps({'status':report['status'],'metrics':total,'programs_with_kills':len(eligible),'operator_count':len(operators)},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
