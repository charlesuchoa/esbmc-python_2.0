#!/usr/bin/env python3
"""CE04-DEF: exportação científica sem reexecutar experimentos."""
import argparse,csv,json,hashlib,shutil,zipfile
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter

def sha(p):
    with p.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def check(ok,msg):
    if not ok: raise ValueError(msg)
def esc(s):
    mapping={'\\':r'\textbackslash{}','_':r'\_','%':r'\%','&':r'\&','#':r'\#','$':r'\$','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}'}
    return ''.join(mapping.get(c,c) for c in str(s))
def table(p,title,header,rows,long=False):
    spec='l'+'r'*(len(header)-1) if not long else 'llll'
    line=lambda r:' & '.join(map(esc,r))+r' \\'+'\n'
    if long:
        s=r'\begin{longtable}{'+spec+'}\n'+r'\caption{'+esc(title)+r'}\label{tab:'+p.stem+'}\\'+'\n'+r'\toprule'+'\n'+line(header)+r'\midrule\endfirsthead'+'\n'+r'\toprule'+'\n'+line(header)+r'\midrule\endhead'+'\n'+''.join(map(line,rows))+r'\bottomrule\end{longtable}'+'\n'
    else:
        s=r'\begin{table}[htbp]'+'\n'+r'\centering\small'+'\n'+r'\caption{'+esc(title)+'}\n'+r'\label{tab:'+p.stem+'}\n'+r'\begin{tabular}{'+spec+'}\n'+r'\toprule'+'\n'+line(header)+r'\midrule'+'\n'+''.join(map(line,rows))+r'\bottomrule'+'\n'+r'\end{tabular}'+'\n'+r'\end{table}'+'\n'
    p.write_text(s,encoding='utf-8')
def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--root',type=Path,default=Path.cwd()); ap.add_argument('--bc',type=Path); ap.add_argument('--somente-exportar',action='store_true'); args=ap.parse_args(); root=args.root.resolve()
    bc=args.bc or sorted((root/'consolidado').glob('CE04-BC_*'))[-1]; bc=bc.resolve()
    m=json.loads((bc/'metricas_experimentais.json').read_text()); r=read(bc/'matriz_rastreabilidade.csv'); g=read(bc/'resultados_globais.csv'); a=read(bc/'tentativas_formais.csv')
    check(not m['fixture'] and m['pendencias']==0 and len(r)==40 and len({x['id'] for x in r})==40 and len(g)==338 and len(a)==62,'Consolidação inválida')
    check(json.loads((bc/'pendencias_ce04_bc.json').read_text())==[],'Pendências BC')
    for k,v in m['campanhas'].items(): check(Counter(x['status'] for x in g if x['campanha']==k)==v['status'],f'Campanha {k}')
    check(Counter(x['formal_classificacao'] for x in r)==m['formal_por_programa'],'Classificação formal')
    check(Counter(x['ce02'] for x in r)==m['ce02'],'CE02')
    if not args.somente_exportar:
        for x in r:
            for d,k in [('originais','sha256_original'),('lote_inicial','sha256_lote')]: check(sha(root/d/x['arquivo'])==x[k],f'Hash base {x["id"]}')
        audit=sorted((root/'consolidado').glob('CE04-A-R1_*'))[-1]; check(json.loads((audit/'resumo_ce04_a_r1.json').read_text())['status']=='OK','Auditoria pendente')
        for line in (bc/'SHA256SUMS.txt').read_text().splitlines():
            h,n=line.split('  ',1); check(sha(bc/n)==h,f'Hash BC {n}')
    out=root/'consolidado'/('CE04-DEF_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')); out.mkdir(parents=True)
    t=out/'tabelas'; f=out/'figuras'; d=out/'documentacao'
    for p in [t,f,d]: p.mkdir()
    def tab(name,title,h,rows,long=False): table(t/(name+'.tex'),title,h,rows,long)
    static=[]
    for tool,ok in [('python','EXECUCAO_SEM_EXCECAO'),('bandit','NO_FINDINGS'),('flake8','NO_FINDINGS')]:
        z=[x for x in g if x['campanha']=='c' and x['ferramenta']==tool]; n=sum(x['status']==ok for x in z); static.append((tool,len(z),n,len(z)-n))
    hyp=[]
    for v in ['original_referencia','mutante','sem_mutacao']:
        z=[x for x in g if x['campanha']=='d' and x['variante']==v]; hyp.append((v,sum(x['status']=='PASS' for x in z),sum(x['status']=='FAIL' for x in z)))
    det=m['deteccao_semeados']; detection=[('CPython',det['cpython']),('Bandit',0),('Flake8',0),('ESBMC completo',0),('Hypothesis',det['hypothesis']),('ESBMC instrumentado',det['esbmc_instrumentado_sintese_historica']),('Híbrida',sum(x['cpython']=='ERRO_EXECUCAO' or x['hypothesis']=='FAIL' or x['formal_classificacao']=='DEFEITO_SEMEADO_DETECTADO' for x in r if x['classe']=='defeito_semeado'))]
    evolution=[]
    for k in ['e','e2','e3']:
        c=m['campanhas'][k]['status']; evolution.append((k.upper(),c.get('SUCCESS',0),c.get('FAIL',0),sum(c.values())-c.get('SUCCESS',0)-c.get('FAIL',0)))
    reg=[(x['id'],int(x['regressao_corrigido_pass']),int(x['regressao_corrigido_total'])) for x in r if int(x['regressao_corrigido_total'])]
    formal_labels={'DEFEITO_SEMEADO_DETECTADO':'Defeito semeado','PROPRIEDADE_SATISFEITA':'Propriedade satisfeita','VIOLACAO_ADICIONAL':'Violação adicional','INCONCLUSIVO':'Inconclusivo'}
    formal=[(formal_labels[k],v) for k,v in m['formal_por_programa'].items()]
    tab('tab_caracterizacao','Caracterização do benchmark',['Indicador','Quantidade'],[('Programas',40),('Arquivos-base',80),('Casos distintos',m['casos_distintos']),('Defeitos semeados',m['semeados']),('Sem mutação',40-m['semeados'])])
    tab('tab_analise_estatica','Execução nominal e análise estática',['Ferramenta','Total','Sem ocorrência','Com ocorrência'],static)
    tab('tab_deteccao_defeitos','Detecções confirmadas dos defeitos semeados',['Técnica','Detecções','Taxa (%)'],[(k,n,f'{100*n/16:.2f}'.replace('.',',')) for k,n in detection])
    tab('tab_hypothesis','Testes baseados em propriedades',['Variante','PASS','FAIL'],hyp)
    tab('tab_esbmc_ce02','ESBMC sobre programas completos',['Classificação','Quantidade'],list(m['ce02'].items()))
    tab('tab_esbmc_instrumentado','Resultados por programa instrumentado',['Classificação','Quantidade'],formal)
    tab('tab_evolucao_formal','Tentativas formais complementares',['Campanha','SUCCESS','FAIL bruto','Outros'],evolution)
    tab('tab_regressao','Regressão das versões corrigidas',['Programa','PASS','Total'],reg)
    tab('tab_rastreabilidade','Síntese da rastreabilidade dos programas',['ID','CPython','Hypothesis','Formal'],[(x['id'],'Erro' if x['cpython']=='ERRO_EXECUCAO' else 'Sem exceção',x['hypothesis'],formal_labels[x['formal_classificacao']]) for x in r],True)
    # Gráficos vetoriais PGFPlots: compilação no Overleaf, sem dependências Python.
    def plot(name,labels,series):
        s=r'\begin{tikzpicture}'+'\n'+r'\begin{axis}[ybar, width=0.95\linewidth,height=6cm,ymin=0,xtick=data,xticklabels={'+','.join(esc(x) for x in labels)+r'},xticklabel style={rotate=35,anchor=east,font=\scriptsize},ylabel={Quantidade},legend style={at={(0.5,1.02)},anchor=south,legend columns=-1},nodes near coords,nodes near coords style={font=\tiny}]'+'\n'
        for label,values in series: s+=r'\addplot coordinates {'+' '.join(f'({i},{v})' for i,v in enumerate(values))+'};\n'+r'\addlegendentry{'+esc(label)+'}\n'
        (f/(name+'.tex')).write_text(s+r'\end{axis}'+'\n'+r'\end{tikzpicture}'+'\n',encoding='utf-8')
    plot('fig_deteccao_defeitos',[x[0] for x in detection],[('Detecções',[x[1] for x in detection])]); plot('fig_hypothesis',[x[0] for x in hyp],[('PASS',[x[1] for x in hyp]),('FAIL',[x[2] for x in hyp])]); plot('fig_esbmc_ce02',['Timeout','SIGSEGV','SIGKILL provável','SIGABRT','Conversão'],[('Execuções',[m['ce02'][k] for k in ['TIMEOUT','FALHA_INTERNA_SIGSEGV','TIMEOUT_SIGKILL_PROVAVEL','FALHA_INTERNA_SIGABRT','ERRO_CONVERSAO']])]); plot('fig_evolucao_formal',[x[0] for x in evolution],[(label,[x[i] for x in evolution]) for i,label in [(1,'SUCCESS'),(2,'FAIL bruto'),(3,'Outros')]]); plot('fig_resultados_formais',[x[0] for x in formal],[('Programas',[x[1] for x in formal])]); plot('fig_regressao',[x[0] for x in reg],[('PASS',[x[1] for x in reg])])
    docs={'README.md':'# Benchmark de verificação híbrida de Python\n\n40 programas, 56 casos distintos e 16 defeitos semeados. Consulte a matriz CSV e os registros originais.\n\nOverleaf: carregue tabelas/ e figuras/; use booktabs, longtable, tikz e pgfplots (compat=1.18). Inclua os arquivos com \\input. As figuras são fontes vetoriais, não PDFs pré-compilados.\n','metodologia.md':'# Metodologia\n\nCE02: programas completos. CE03-C: execução nominal e análise estática. CE03-D: propriedades. CE03-E/E2/E3: modelos instrumentados e tentativas sucessivas. CE03-F: regressão. CE04: auditoria e consolidação. Os 338 registros CE03 incluem as 62 tentativas formais complementares.\n','reproducibilidade.md':'# Reprodutibilidade\n\nUbuntu 24.04.5, Python 3.12.3, ESBMC 8.4.0, Z3 4.8.12. Consulte os requirements e comandos arquivados por campanha. Recrie o ambiente virtual com python3 -m venv .venv e instale as dependências registradas para a campanha correspondente. Execute os scripts a partir da raiz, em cópia de trabalho. Confira os manifestos conforme sua convenção de caminhos. CE04 não repete experimentos.\n','limitacoes.md':'# Limitações\n\nOs 16 defeitos semeados foram detectados por Hypothesis e ESBMC instrumentado; não há ganho quantitativo da união sobre Hypothesis. Propriedades e domínios diferem. A instrumentação não prova o programa integral; P31 usa obrigações composicionais. Seis programas têm resultado formal inconclusivo. FAIL bruto em E/E2 para P14 é exceção, não violação matemática confirmada. SIGKILL de P13 tem causa indeterminada. P21/P23 são limitações de modelos físicos simplificados; P35 tem instabilidade numérica adicional. Correção numérica P35 não verificada formalmente. Cinco reproduções históricas confirmadas em CG01-C4B; onze revisadas historicamente. Ausência de achados estáticos não garante segurança.\n','CITATION.cff':'cff-version: 1.2.0\nmessage: "Cite este artefato experimental."\ntitle: "Benchmark de verificação híbrida de programas Python"\nauthors:\n  - family-names: "Uchoa de Lima"\n    given-names: "Francisco Charles"\nversion: "1.0"\n'}
    for name,content in docs.items(): (d/name).write_text(content,encoding='utf-8')
    for name in ['metricas_experimentais.json','matriz_rastreabilidade.csv','resultados_globais.csv','tentativas_formais.csv']: shutil.copy2(bc/name,out/name)
    shutil.copy2(__file__,out/'script_executado.py')
    summary={'status':'OK','somente_exportar':args.somente_exportar,'tabelas':9,'figuras_tex':6,'novas_execucoes':False,'fonte_bc':str(bc),'pacote':None}
    if not args.somente_exportar:
        package=out.parent/(out.name+'_repositorio.zip'); summary['pacote']=package.name
    (out/'resumo_ce04_def.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
    (out/'SHA256SUMS.txt').write_text(''.join(f'{sha(p)}  {p.relative_to(out).as_posix()}\n' for p in sorted(out.rglob('*')) if p.is_file() and p.name!='SHA256SUMS.txt'))
    if not args.somente_exportar:
        excluded={'.git','.venv','__pycache__','.hypothesis','.pytest_cache','.mypy_cache'}
        with zipfile.ZipFile(package,'x',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for p in sorted(root.rglob('*')):
                rel=p.relative_to(root)
                if any(x in excluded for x in rel.parts) or p.is_symlink() or not p.is_file() or p.suffix=='.zip' or p.name in {'.env'} or p.suffix in {'.pem','.key'}: continue
                z.write(p,Path(root.name)/rel)
        with zipfile.ZipFile(package) as z: check(z.testzip() is None,'ZIP inválido')
        package.with_suffix('.zip.sha256').write_text(f'{sha(package)}  {package.name}\n')
    print(json.dumps(summary,ensure_ascii=False,indent=2)); print(out)
if __name__=='__main__': main()
