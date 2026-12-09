#!/usr/bin/env python3
import csv, hashlib, json, math, runpy, shutil, subprocess, sys, time, struct, difflib, platform
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter
from hypothesis import given, settings, seed, strategies as st

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x): p.write_text(json.dumps(x,indent=2,ensure_ascii=False,allow_nan=False)+'\n',encoding='utf-8')
def replace(s,a,b):
    if s.count(a)!=1: raise ValueError('Ancora divergente: '+a)
    return s.replace(a,b)
def fix(n,s):
    if n==21: return replace(s,'return 2.0 * (vm - 2.0 * queda_diodo) / math.pi','return 2.0 * max(0.0, vm - 2.0 * queda_diodo) / math.pi')
    if n==23: return replace(s,'    ib = corrente_base(vcc, 0.7, rb)\n    ic = corrente_coletor(beta, ib)','    ib = max(0.0, corrente_base(vcc, 0.7, rb))\n    ic = min(corrente_coletor(beta, ib), max(0.0, (vcc - 0.2) / rc))')
    s=replace(s,'def tempo_iec_normal_inverso','import math\n\n\ndef tempo_iec_normal_inverso')
    return replace(s,'    m = corrente / pickup\n    return tms * 0.14 / (m ** 0.02 - 1.0)','    delta = (corrente - pickup) / pickup\n    denominador = math.expm1(0.02 * math.log1p(delta))\n    return tms * 0.14 / denominador')
F=lambda a,b: st.floats(min_value=float(a),max_value=float(b),allow_nan=False,allow_infinity=False)
def bits(s): return struct.unpack('>d',bytes.fromhex(s))[0]
def worker(n,path,out):
    m=runpy.run_path(str(path)); results=[]
    def test(name,fn,args,expected=True):
        try:
            val,ok=fn(*args); status='PASS' if ok else 'FAIL'; err=None
        except Exception as e:
            val=None; status='FAIL' if isinstance(e,(ArithmeticError,AssertionError,ValueError)) else 'TOOL_ERROR'; err=repr(e)
        results.append(dict(teste=name,entradas=args,resultado=val,status=status,erro=err))
    if n==21:
        def prop(v,d):
            z=m['vmedio_ponte'](v,d); return z,math.isfinite(z) and z>=0 and m['ripple_capacitivo'](1,60,.001)>=0
        cases=[('hypothesis',(0.,1.)),('esbmc',(bits('0000000000000002'),1.)),('limiar',(2.,1.)),('acima',(math.nextafter(2.,math.inf),1.)),('nominal',(25.,.7))]; strategy=st.tuples(F(0,440),F(.2,1))
    elif n==23:
        def prop(r):
            ib,ic,vc=m['ponto_operacao'](12,r,100,100); return [ib,ic,vc],ib>0 and ic>0 and 0<=vc<=12
        cases=[('hypothesis',(1000.,)),('esbmc',(bits('40a68635a184d72a'),)),('nominal',(100000.,)),('limiar',(113000/11.8,))]; strategy=st.tuples(F(1000,100000))
    else:
        def prop(p):
            z=m['atua'](p,p); return z,not z
        cases=[('hypothesis',(1.,)),('esbmc',(2.0000000002328306,)),('nominal',(100.,))]; strategy=st.tuples(F(1,500))
        def numeric(i,p,t):
            z=m['tempo_iec_normal_inverso'](i,p,t); return z,math.isfinite(z) and z>0
        for p in (1.,100.,500.):
            test('adjacente_pickup',numeric,(math.nextafter(p,math.inf),p,.2))
        test('nominal_tempo',numeric,(200.,100.,.2))
        test('igualdade_fluxo',lambda p:(m['tempo_iec_normal_inverso'](p,p,.2),False) if m['atua'](p,p) else (None,True),(2.0000000002328306,))
        def numeric_prop(p,f,t):
            i=math.nextafter(p,math.inf) if f==0 else p*(1+f)
            if i<=p: i=math.nextafter(p,math.inf)
            z,ok=numeric(i,p,t); return z,ok
    for name,args in cases: test(name,prop,args)
    def campaign(name,fn,strat):
        count=0; last=None
        @seed(20261208)
        @settings(max_examples=1000,deadline=None,database=None)
        @given(strat)
        def trial(args):
            nonlocal count,last
            count+=1
            try:
                _,ok=fn(*args); assert ok
            except Exception as e:
                last={'entradas':args,'erro':repr(e)}; raise
        try: trial(); status='PASS'
        except (AssertionError,ArithmeticError,ValueError): status='FAIL'
        except Exception: status='TOOL_ERROR'
        results.append(dict(teste=name,status=status,chamadas=count,contraexemplo=last))
    campaign('hypothesis_regressao',prop,strategy)
    if n==35: campaign('hypothesis_numerico',numeric_prop,st.tuples(F(1,500),F(0,3),F(.05,1)))
    save(out,results)
def main():
    root=Path.cwd(); manifest=root/'documentacao/manifesto.csv'; rows=list(csv.DictReader(manifest.open(encoding='utf-8-sig')))
    assert len(rows)==40 and len({r['id'] for r in rows})==40
    def audit():
        for r in rows:
            for folder,key in [('originais','sha256_original'),('lote_inicial','sha256_lote_inicial')]:
                if sha(root/folder/r['arquivo'])!=r[key]: raise ValueError('Hash divergente: '+r['arquivo'])
    audit(); dest=root/'resultados'/('CE03-F_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')); dest.mkdir(parents=True)
    shutil.copy2(__file__,dest/'script_executado.py'); shutil.copy2(manifest,dest/'manifesto.csv')
    with (dest/'requirements.txt').open('w') as o: subprocess.run([sys.executable,'-m','pip','freeze'],stdout=o,check=True)
    save(dest/'ambiente.json',{'python':sys.version,'plataforma':platform.platform(),'seed':20261208,'max_examples':1000})
    results=[]
    for n in (21,23,35):
        r=next(r for r in rows if int(r['id'])==n); orig=root/'originais'/r['arquivo']; s=orig.read_text(encoding='utf-8'); variants={'original':s,'corrigido':fix(n,s)}
        if n==35: variants['mutante']=(root/'lote_inicial'/r['arquivo']).read_text(encoding='utf-8')
        for v,src in variants.items():
            d=dest/f'P{n:02d}'/v; d.mkdir(parents=True); p=d/r['arquivo']; p.write_text(src,encoding='utf-8'); compile(src,str(p),'exec')
            if v=='corrigido': (d/'correcao.diff').write_text(''.join(difflib.unified_diff(s.splitlines(True),src.splitlines(True),fromfile='original',tofile='corrigido')))
            start=time.monotonic(); cmd=[sys.executable,str(dest/'script_executado.py'),'--worker',str(n),str(p),str(d/'testes.json')]; (d/'comando.json').write_text(json.dumps(cmd))
            with (d/'stdout.log').open('wb') as o,(d/'stderr.log').open('wb') as e:
                try: rc=subprocess.run(cmd,stdout=o,stderr=e,timeout=60).returncode
                except subprocess.TimeoutExpired: rc=124
            tests=json.loads((d/'testes.json').read_text()) if rc==0 and (d/'testes.json').exists() else []
            with (d/'nominal_stdout.log').open('wb') as o,(d/'nominal_stderr.log').open('wb') as e:
                try: nominal=subprocess.run([sys.executable,str(p)],stdout=o,stderr=e,timeout=30).returncode
                except subprocess.TimeoutExpired: nominal=124
            result=dict(id=f'P{n:02d}',variante=v,sha256=sha(p),codigo_worker=rc,codigo_nominal=nominal,duracao_s=time.monotonic()-start,testes=tests,por_status=dict(Counter(t['status'] for t in tests)))
            results.append(result); save(d/'resultado.json',result); print(result['id'],v,result['por_status'],'nominal=',nominal,flush=True)
    audit(); save(dest/'resultados_ce03_f.json',results)
    with (dest/'resultados_ce03_f.csv').open('w',newline='') as o:
        w=csv.DictWriter(o,fieldnames=['id','variante','teste','status','detalhes']); w.writeheader()
        for r in results:
            for t in r['testes']: w.writerow(dict(id=r['id'],variante=r['variante'],teste=t['teste'],status=t['status'],detalhes=json.dumps(t,ensure_ascii=False)))
    save(dest/'resumo_ce03_f.json',{'variantes':len(results),'hashes_80_preservados':True,'por_status':dict(Counter(t['status'] for r in results for t in r['testes'])),'workers_com_erro':sum(r['codigo_worker']!=0 for r in results),'nominais_com_erro':sum(r['codigo_nominal']!=0 for r in results)})
    (dest/'diagnosticos_ce03_f.txt').write_text('\n'.join(json.dumps(r,ensure_ascii=False) for r in results),encoding='utf-8')
    (dest/'evidencias_sha256.txt').write_text(''.join(f'{sha(p)}  {p.relative_to(dest)}\n' for p in sorted(dest.rglob('*')) if p.is_file()))
    print('RESULTADOS:',dest)
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='--worker': worker(int(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]))
    else: main()
