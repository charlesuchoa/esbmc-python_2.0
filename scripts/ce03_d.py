#!/usr/bin/env python3
import csv, hashlib, json, math, os, runpy, shlex, subprocess, sys, time
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
from hypothesis import given, settings, seed, strategies as st

F=lambda a,b: st.floats(min_value=float(a),max_value=float(b),allow_nan=False,allow_infinity=False)
I=st.integers
# Each entry: generated arguments, executable property, description.
# m is the namespace of the actual benchmark file.
def close(a,b): return math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-10)
def check(n,m,x):
    f=lambda name,*args: m[name](*args)
    a=x[0]; b=x[1] if len(x)>1 else None
    if n==1: return close(f('corrente',a,b)*b,a)
    if n==2: return 0<f('divisor_sem_carga',10,2*b+a,b)<5
    if n==3: return f('serie',[a,b])>0
    if n==4: return f('saida_ponte',5,a,a,a,a)==0
    if n==5: return f('tensao_carga',a,10000,1e-4,0)==0
    if n==6: return 0<f('ganho',a+b,1000)<=f('ganho',a,1000)<=1
    if n==7: return 0<=f('ganho_passa_alta',a,1000)<=f('ganho_passa_alta',a+b,1000)<=1
    if n==8: return close(f('ganho_indutor_saida',a,b)**2+f('ganho_resistor_saida',a,b)**2,1)
    if n==9: return f('corrente_crescimento',a,12,.5,0)==0
    if n==10:
        r,l,c=x; z=f('frequencia_ressonancia',l,c); q=f('fator_qualidade_serie',r,l,c); return z>0 and q>0 and close(f('largura_banda',z,q),r/(2*math.pi*l))
    if n==11:
        r,fr,l,c=x; z=f('serie',[f('z_resistor',r),f('z_indutor',fr,l),f('z_capacitor',fr,c)]); return close(z.real,r) and close(z.imag,2*math.pi*fr*l-1/(2*math.pi*fr*c))
    if n==12: return 0<=f('potencia_ativa',220,10,a)<=2200
    if n==13: return f('kvar_capacitor',a,min(b,x[2]),max(b,x[2]))>=0
    if n==14:
        z=f('tensoes_fase',a); return abs(sum(z.values()))<=1e-10 and close(abs(f('tensao_linha',z['Va'],z['Vb'])),math.sqrt(3)*a)
    if n==15: return 0<f('tensao_secundaria',a,1000,200)<a
    if n==16: return f('regulacao_percentual',a,a)==0 and f('regulacao_percentual',a+b,a)>=0
    if n==17: return f('torque',.1,f('corrente_armadura',a,a*b,2))>=0
    if n==18: return 0<f('escorregamento',1800,a)<1
    if n==19: return f('corrente_partida',a,b)>=a
    if n==20: return 0<=f('valor_medio_meia_onda',a)<=f('valor_rms_meia_onda',a)
    if n==21: return f('vmedio_ponte',a,b)>=0 and f('ripple_capacitivo',1,60,.001)>=0
    if n==22:
        ir=f('corrente_resistor',15,5.1,330); return 0<f('corrente_zener',ir,f('corrente_carga',5.1,a))<ir
    if n==23:
        ib,ic,vc=f('ponto_operacao',12,a,100,100); return ib>0 and ic>0 and 0<=vc<=12
    if n==24: return f('perda_conducao',a,.01)>=0 and f('energia_chaveamento',b,a,1e-7,1e-7,20000)>=0
    if n==25: return f('ganho_inversor',a,10000)<0
    if n==26: return f('ganho_nao_inversor',a,b)>=1
    if n==27: return 0<=f('corrente_diodo',a,1e-12,1,.026)<=f('corrente_diodo',a+b,1e-12,1,.026)
    if n==28: return 0<=f('codigo_adc',a,3.3,12)<=4095
    if n==29: return 0<=f('valor_medio_pwm',a,b)<=a
    if n==30: return 0<=f('frequencia_alias',a,b)<=b/2+1e-9
    if n==31: return close(f('rms',list(x)),math.sqrt(math.fsum(v*v for v in x)/4))
    if n==32: return f('thd',a,[0,0])==0 and f('thd',a,[b,-b])>=0
    if n==33: return 0<f('resistencia_cabo',1.72e-8,a,b+x[2])<=f('resistencia_cabo',1.72e-8,a,b)
    if n==34: return 0<f('corrente_curto',a,b+x[2])<=f('corrente_curto',a,b)
    if n==35: return not f('atua',a,a)
    if n==36: return f('potencia_ativa',a,b,.1,0)==0
    if n==37: return f('energia_diaria',f('ajustar_temperatura',f('potencia_painel',a,2,.2),b),5)>=0
    if n==38: return f('atualizar_soc',a,b,60,1)<=a
    if n==39: return f('decidir_perturbacao',a+1,b,a,b+1,.5)<0
    if n==40:
        z=f('gerar_referencias',a,b,.0001,10); return all(max(abs(v) for v in row[1:])<=a+1e-12 and abs(sum(row[1:]))<=1e-10 for row in z)
    raise ValueError(n)

S={1:(F(1,48),F(1,10000)),2:(F(0,80000),F(1000,10000)),3:(F(100,1000),F(100,1000)),4:(F(100,1000),),5:(F(1,24),),6:(F(0,100000),F(0,100000)),7:(F(0,100000),F(0,100000)),8:(F(0,100000),F(1,10000)),9:(F(1,48),),10:(F(1,1000),F(.001,1),F(1e-7,.001)),11:(F(1,1000),F(1,10000),F(.001,1),F(1e-7,.001)),12:(F(.5,1),),13:(F(1,100),F(.5,1),F(.5,1)),14:(F(1,440),),15:(F(110,440),),16:(F(1,440),F(0,100)),17:(F(1,440),F(0,1)),18:(I(1500,1799),),19:(F(1,1000),F(1,10)),20:(F(0,440),),21:(F(0,440),F(.2,1)),22:(F(200,1000),),23:(F(1000,100000),),24:(F(0,100),F(1,100)),25:(F(1000,100000),),26:(F(0,100000),F(1,100000)),27:(F(0,.4),F(0,.4)),28:(F(-1,5),),29:(F(1,24),F(0,1)),30:(F(0,100000),F(1,10000)),31:(F(-20,20),)*4,32:(F(1,440),F(0,100)),33:(F(1,1000),F(1,100),F(0,100)),34:(F(1,440),F(.01,10),F(0,10)),35:(F(1,500),),36:(F(.8,1.2),F(.8,1.2)),37:(F(0,1200),F(-20,85)),38:(F(0,100),F(1,30)),39:(F(10,29),F(0,199)),40:(F(0,1),F(1,100))}

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,obj): p.write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf-8')
def worker(n,path,out):
    m=runpy.run_path(str(path)); count=0; last=None
    @seed(20261208)
    @settings(max_examples=1000,deadline=None,database=None,print_blob=True)
    @given(st.tuples(*S[n]))
    def prop(x):
        nonlocal count,last
        count+=1
        try:
            assert check(n,m,x), 'Propriedade violada'
        except Exception as e:
            last={'entradas':x,'tipo':type(e).__name__,'mensagem':str(e)}
            raise
    try:
        prop(); status='PASS'
    except Exception as e:
        import traceback; traceback.print_exc()
        status='FAIL' if last is not None and not isinstance(e, (ImportError, AttributeError, KeyError, TypeError, NameError)) and type(e).__name__ not in ('FlakyFailure','Flaky','Unsatisfiable') else 'INCONCLUSIVO'
    save(out,{'status':status,'chamadas':count,'contraexemplo':last if status=='FAIL' else None})
    return {'PASS':0,'FAIL':1,'INCONCLUSIVO':2}[status]

def main():
    root=Path.cwd(); manifest=root/'documentacao/manifesto.csv'; rows=list(csv.DictReader(manifest.open(encoding='utf-8-sig')))
    assert len(rows)==40 and sum(r['classe_referencia']=='defeito_semeado' for r in rows)==16
    def validate():
        for r in rows:
            for folder,key in [('originais','sha256_original'),('lote_inicial','sha256_lote_inicial')]: assert digest(root/folder/r['arquivo'])==r[key],r['arquivo']
    validate(); dest=root/'resultados'/('CE03-D_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')); dest.mkdir(parents=True)
    (dest/'script_executado.py').write_bytes(Path(__file__).read_bytes()); (dest/'manifesto.csv').write_bytes(manifest.read_bytes())
    with (dest/'requirements.txt').open('w') as o: subprocess.run([sys.executable,'-m','pip','freeze'],stdout=o,check=True)
    results=[]; env=dict(os.environ,PYTHONDONTWRITEBYTECODE='1')
    for r in rows:
        n=int(r['id']); variants=[('mutante','lote_inicial'),('original_referencia','originais')] if r['classe_referencia']=='defeito_semeado' else [('sem_mutacao','originais')]
        for variant,folder in variants:
            p=root/folder/r['arquivo']; d=dest/f'P{n:02d}'/variant; d.mkdir(parents=True)
            cmd=['/usr/bin/time','-f','%e %U %S %M','-o',str(d/'recursos.txt'),'timeout','--kill-after=5s','60s',sys.executable,str(dest/'script_executado.py'),'--worker',str(n),str(p),str(d/'worker.json')]
            (d/'comando.txt').write_text(shlex.join(cmd)+'\n'); start=time.perf_counter(); utc=datetime.now(timezone.utc).isoformat()
            with (d/'stdout.txt').open('wb') as o,(d/'stderr.txt').open('wb') as e: rc=subprocess.run(cmd,stdout=o,stderr=e,env=env).returncode
            w=json.loads((d/'worker.json').read_text()) if (d/'worker.json').exists() else {'status':'INCONCLUSIVO','chamadas':None,'contraexemplo':None}
            if rc==124: w['status']='TIMEOUT'
            elif rc not in (0,1,2) or (rc==0 and w['status']!='PASS') or (rc==1 and w['status']!='FAIL'): w['status']='TOOL_ERROR'
            metrics=(d/'recursos.txt').read_text().splitlines()[-1].split() if (d/'recursos.txt').exists() else []
            result=dict(id=f'P{n:02d}',variante=variant,arquivo=r['arquivo'],sha256=digest(p),inicio_utc=utc,codigo_saida=rc,duracao_s=time.perf_counter()-start,rss_kib=metrics[-1] if len(metrics)==4 else '',**w)
            save(d/'resultado.json',result); results.append(result); print(len(results),result['id'],variant,w['status'],flush=True)
            with (dest/'resultados_ce03_d.csv').open('w',newline='') as o:
                writer=csv.DictWriter(o,fieldnames=list(result)); writer.writeheader(); writer.writerows(results)
    validate(); save(dest/'resumo_ce03_d.json',{'total':len(results),'por_variante':{v:dict(Counter(r['status'] for r in results if r['variante']==v)) for v in ('mutante','original_referencia','sem_mutacao')},'seed':20261208,'max_examples':1000,'python':sys.version})
    save(dest/'resultados_ce03_d.json',results)
    with (dest/'diagnosticos_ce03_d.txt').open('w') as o:
        for r in results:
            if r['status']!='PASS': o.write(json.dumps(r,ensure_ascii=False)+'\n'+(dest/r['id']/r['variante']/'stderr.txt').read_text(errors='replace')+'\n')
    files=sorted(p for p in dest.rglob('*') if p.is_file()); (dest/'evidencias_sha256.txt').write_text(''.join(f'{digest(p)}  {p.relative_to(dest)}\n' for p in files)); print('DIRETORIO_FINAL='+str(dest))

if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--worker': sys.exit(worker(int(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4])))
    main()
