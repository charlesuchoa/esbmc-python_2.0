#!/usr/bin/env python3
"""CE03-E3: final recovery round; preserve original evidence and audit transformations."""
import ast, csv, hashlib, json, math, os, random, re, shlex, shutil, struct, subprocess, time
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

BASE='CE03-E2_20261208T202621629903Z'

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dump(p,x): p.write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

# Scalar projections and exact specializations on the previous fixed-parameter domains.
SPECIAL={
11: ('def real_resistor(r: float) -> float:\n    return r\n', 'z_resistor(a).real', 'real_resistor(a)', 'Projecao real de complex(r,0); nao verifica suporte a complexos.'),
14: ('def real_fasor_zero(magnitude: float) -> float:\n    return magnitude * 1.0\n', 'fasor(a, 0.0).real', 'real_fasor_zero(a)', 'Fase zero: exp(0j)=1+0j; somente componente real.'),
32: ('def thd_zero(fundamental: float) -> float:\n    return 0.0 / fundamental\n', 'thd(a, [0.0, 0.0])', 'thd_zero(a)', 'Dois harmonicos fixos nulos: soma=0 e sqrt(0)=0.'),
36: ('def potencia_zero(v1: float) -> float:\n    return v1 * 1.0 / 0.1 * 0.0\n', 'potencia_ativa(a, 1.0, 0.1, 0.0)', 'potencia_zero(a)', 'Angulo fixo zero: sin(0)=0.'),
40: ('def referencia_zero(indice: float) -> float:\n    return indice * 0.0\n', 'referencia_senoidal(a, 60.0, 0.0, 0.0)', 'referencia_zero(a)', 'Tempo e fase fixos zero: sin(0)=0.'),
}

def transform(n,variant,old):
    tree=ast.parse(old); prop=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=='verificar')
    if n in SPECIAL:
        body, before, after, note=SPECIAL[n]
        harness=ast.unparse(prop).replace(before,after)
        assert before not in harness and after in harness
        return body+'\n'+harness.replace('def verificar(a: float):','def verificar(a: float) -> None:')+'\n',note,'ESPECIALIZADO'
    if n==23:
        body='def vc_escalar(rb: float) -> float:\n    ib: float = (12.0 - 0.7) / rb\n    ic: float = 100.0 * ib\n'
        if variant=='corrigido_proposto':
            body+='    if ib < 0.0:\n        ib = 0.0\n    ic = 100.0 * ib\n    limite: float = (12.0 - 0.2) / 100.0\n    if ic > limite:\n        ic = limite\n'
        body+='    return 12.0 - ic * 100.0\n'
        harness=ast.unparse(prop).replace('ponto_operacao(12.0, a, 100.0, 100.0)[2]','vc_escalar(a)')
        assert 'vc_escalar(a)' in harness
        return body+'\n'+harness.replace('def verificar(a: float):','def verificar(a: float) -> None:')+'\n','Projecao do terceiro elemento; parametros fixos; min/max por condicionais.','PROJECAO'
    # Keep actual operations, including sqrt, exp and round, rather than assume their results.
    class Typed(ast.NodeTransformer):
        def visit_FunctionDef(self,node):
            self.generic_visit(node)
            for a in node.args.args: a.annotation=ast.Name(id='float',ctx=ast.Load())
            node.returns=ast.Constant(None) if node.name=='verificar' else ast.Name(id='float',ctx=ast.Load())
            return node
        def visit_Attribute(self,node):
            if isinstance(node.value,ast.Name) and node.value.id=='math' and node.attr=='pi': return ast.copy_location(ast.Constant(math.pi),node)
            return self.generic_visit(node)
    new=ast.unparse(ast.fix_missing_locations(Typed().visit(tree)))+'\n'
    if n==21 and variant=='corrigido_proposto':
        new=new.replace('return 2.0 * max(0.0, vm - 2.0 * queda_diodo) / 3.141592653589793','tensao: float = vm - 2.0 * queda_diodo\n    if tensao < 0.0:\n        tensao = 0.0\n    return 2.0 * tensao / 3.141592653589793')
        assert 'max(' not in new
    if n==33:
        new=new.replace('area_m2 =','area_m2: float =')
    if n==37:
        # Explicit default argument, retaining arithmetic order.
        new=new.replace('85.0)', '85.0, -0.004)')
    if n==6:
        # Preserve **2 rather than silently change Python pow rounding.
        pass
    return new,'Tipagem explicita; literal pi identico; condicionais/default explicitos quando aplicavel. Operacoes matematicas preservadas.','ESTRUTURAL'

def outcome(fn,a):
    try: fn(a); return 'PASS'
    except AssertionError: return 'FAIL'
    except Exception as e: return type(e).__name__+': '+str(e)

def namespace(s):
    d={}; exec(compile(s,'modelo.py','exec'),d); return d

def sample(old,new,domain):
    lo,hi=map(float,re.findall(r'[-+]?\d+(?:\.\d+)?(?:e[-+]?\d+)?',domain))
    rng=random.Random(20261208)
    xs=[lo,hi,(lo+hi)/2,math.nextafter(lo,hi),math.nextafter(hi,lo)]+[rng.uniform(lo,hi) for _ in range(1000)]
    for x in [0.,1.,2.,1000.,500.,1500.,math.nextafter(2.,math.inf)]:
        if lo<=x<=hi: xs.append(x)
    a,b=namespace(old)['verificar'],namespace(new)['verificar']
    pairs=Counter(); diff=[]; failures=[]
    for x in xs:
        p,q=outcome(a,x),outcome(b,x); pairs[p+' -> '+q]+=1
        if p!=q: diff.append({'a':x,'original':p,'novo':q})
        if p!='PASS' and len(failures)<10: failures.append({'a':x,'original':p,'novo':q})
    return dict(total=len(xs),transicoes=dict(pairs),divergencias=diff,exemplos_falha=failures)

def classify(rc,log):
    if rc==0 and 'VERIFICATION SUCCESSFUL' in log: return 'SUCCESS'
    if rc==1 and 'VERIFICATION FAILED' in log: return 'FAIL'
    return {124:'TIMEOUT',134:'SIGABRT',139:'SIGSEGV',137:'SIGKILL_CAUSA_INDETERMINADA',-6:'SIGABRT',-11:'SIGSEGV'}.get(rc,'INCONCLUSIVO_TOOL_ERROR')

def main():
    root=Path(__file__).resolve().parent.parent; os.chdir(root)
    base=root/'resultados'/BASE
    rows=json.loads((base/'resultados_ce03_e2.json').read_text()); assert len(rows)==18 and len({(r['id'],r['variante']) for r in rows})==18
    manifest=root/'documentacao/manifesto.csv'; sources=list(csv.DictReader(manifest.open(encoding='utf-8-sig')))
    def audit():
        assert len(sources)==40
        for r in sources:
            for folder,key in [('originais','sha256_original'),('lote_inicial','sha256_lote_inicial')]: assert sha(root/folder/r['arquivo'])==r[key],r['arquivo']
    audit()
    prepared=[]
    for r in rows:
        p=root/r['evidencias']/'modelo.py'; assert sha(p)==r['sha256_modelo'],p
        old=p.read_text(); new,note,kind=transform(int(r['id'][1:]),r['variante'],old); compile(new,'modelo.py','exec')
        prepared.append((r,old,new,note,kind,sample(old,new,r['dominio'])))
    for t in ['esbmc','z3','mypy','timeout','/usr/bin/time']: assert shutil.which(t),t
    dest=root/'resultados'/('CE03-E3_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')); dest.mkdir(parents=True)
    shutil.copy2(__file__,dest/'script_executado.py'); shutil.copy2(manifest,dest/'manifesto.csv'); shutil.copy2(base/'resultados_ce03_e2.json',dest/'resultados_anteriores.json')
    for t in ['python','mypy','esbmc','z3']:
        p=subprocess.run([t,'--version'],capture_output=True,text=True); (dest/(t+'_version.txt')).write_text(p.stdout+p.stderr)
    (dest/'requirements.txt').write_text(subprocess.check_output(['python','-m','pip','freeze'],text=True))
    results=[]; diagnostics=[]
    for r,old,new,note,kind,validation in prepared:
        folder=dest/r['id']/r['variante']; folder.mkdir(parents=True)
        (folder/'modelo_anterior.py').write_text(old); m=folder/'modelo.py'; m.write_text(new); dump(folder/'validacao_cpython.json',validation)
        cmd=['/usr/bin/time','-f','real_s=%e\nuser_s=%U\nsys_s=%S\nrss_kib=%M','-o',str(folder/'recursos.txt'),'timeout','-k','5s','60s','esbmc','--python','/usr/bin/python3','--z3','--function','verificar','--assign-param-nondet',str(m)]
        (folder/'comando.txt').write_text(shlex.join(cmd)+'\n'); start=time.monotonic(); rc=None; log=''
        if validation['divergencias']:
            status='INCONCLUSIVO_DIVERGENCIA_AMOSTRAL'
        else:
            with (folder/'stdout.log').open('wb') as out,(folder/'stderr.log').open('wb') as err: rc=subprocess.run(cmd,stdout=out,stderr=err).returncode
            log='\n'.join((folder/f).read_text(errors='replace') for f in ['stdout.log','stderr.log']); status=classify(rc,log)
        metrics=dict(line.split('=',1) for line in (folder/'recursos.txt').read_text().splitlines() if '=' in line) if (folder/'recursos.txt').exists() else {}
        rec=dict(id=r['id'],variante=r['variante'],arquivo=r['arquivo'],status_anterior=r['status'],status=status,codigo_saida=rc,duracao_s=round(time.monotonic()-start,6),rss_kib=metrics.get('rss_kib',''),dominio=r['dominio'],propriedade_anterior=r['propriedade'],tipo_transformacao=kind,justificativa=note,amostras=validation['total'],divergencias=len(validation['divergencias']),sha256_base=r['sha256_base'],sha256_modelo_anterior=r['sha256_modelo'],sha256_modelo=sha(m),evidencias=str(folder.relative_to(root)))
        results.append(rec); dump(folder/'resultado.json',rec); dump(dest/'resultados_ce03_e3.json',results)
        diagnostics.append(json.dumps(rec,ensure_ascii=False)+'\n'+json.dumps(validation,ensure_ascii=False)+'\n'+log)
        with (dest/'resultados_ce03_e3.csv').open('w',newline='') as f: w=csv.DictWriter(f,fieldnames=list(rec)); w.writeheader(); w.writerows(results)
        print(r['id'],r['variante'],status,flush=True)
    audit(); dump(dest/'resumo_ce03_e3.json',dict(total=len(results),por_status=dict(Counter(r['status'] for r in results)),por_tipo=dict(Counter(r['tipo_transformacao'] for r in results)),tempo_acumulado_s=sum(r['duracao_s'] for r in results),timeout_s=60,divergencias=sum(r['divergencias'] for r in results)))
    (dest/'diagnosticos_ce03_e3.txt').write_text('\n\n'.join(diagnostics)); files=sorted(p for p in dest.rglob('*') if p.is_file()); (dest/'evidencias_sha256.txt').write_text(''.join(f'{sha(p)}  {p.relative_to(dest)}\n' for p in files)); print('DIRETORIO_FINAL=',dest)
if __name__=='__main__': main()
