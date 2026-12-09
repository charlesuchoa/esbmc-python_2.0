#!/usr/bin/env python3
"""CE03-E: source-derived bounded properties, original and separate corrections."""
import ast,csv,hashlib,json,math,os,shlex,shutil,subprocess,sys,time
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
# Domain, assertion, functions retained. Some properties are deliberately narrower than CE03-D.
P={
6:('a: float','0.0 <= a <= 100000.0','0.0 < ganho(a, 1000.0) <= 1.0',['ganho']),
7:('a: float','0.0 <= a <= 100000.0','0.0 <= ganho_passa_alta(a, 1000.0) <= 1.0',['ganho_passa_alta']),
8:('a: float','0.0 <= a <= 100000.0','0.0 < ganho_resistor_saida(a, 1000.0) <= 1.0',['ganho_resistor_saida']),
10:('a: float','1.0 <= a <= 1000.0','largura_banda(1000.0, a) > 0.0',['largura_banda']),
11:('a: float','1.0 <= a <= 1000.0','z_resistor(a).real == a',['z_resistor']),
13:('a: float','1.0 <= a <= 100.0','capacitancia_por_fase(a, 220.0, 60.0) > 0.0',['capacitancia_por_fase']),
14:('a: float','1.0 <= a <= 440.0','abs(fasor(a, 0.0).real - a) <= 1e-10',['fasor']),
16:('a: float','1.0 <= a <= 440.0','regulacao_percentual(a, a) == 0.0',['regulacao_percentual']),
17:('a: float','1.0 <= a <= 440.0','torque(0.1, corrente_armadura(a, 0.0, 2.0)) >= 0.0',['torque','corrente_armadura']),
19:('a: float','1.0 <= a <= 1000.0','corrente_partida(a, 5.0) >= a',['corrente_partida']),
20:('a: float','0.0 <= a <= 440.0','0.0 <= valor_medio_meia_onda(a) <= valor_rms_meia_onda(a)',['valor_medio_meia_onda','valor_rms_meia_onda']),
21:('a: float','0.0 <= a <= 440.0','vmedio_ponte(a, 1.0) >= 0.0',['vmedio_ponte']),
23:('a: float','1000.0 <= a <= 100000.0','0.0 <= ponto_operacao(12.0, a, 100.0, 100.0)[2] <= 12.0',['ponto_operacao','corrente_base','corrente_coletor','tensao_coletor']),
24:('a: float','0.0 <= a <= 100.0','perda_conducao(a, 0.01) >= 0.0',['perda_conducao']),
26:('a: float','0.0 <= a <= 100000.0','ganho_nao_inversor(a, 1000.0) >= 1.0',['ganho_nao_inversor']),
27:('a: float','0.0 <= a <= 0.4','corrente_diodo(a, 1e-12, 1.0, 0.026) >= 0.0',['corrente_diodo']),
29:('a: float','0.0 <= a <= 1.0','0.0 <= valor_medio_pwm(24.0, a) <= 24.0',['valor_medio_pwm']),
30:('a: float','0.0 <= a <= 100000.0','0.0 <= frequencia_alias(a, 1000.0) <= 500.000000001',['frequencia_alias']),
32:('a: float','1.0 <= a <= 440.0','thd(a, [0.0, 0.0]) == 0.0',['thd']),
33:('a: float','1.0 <= a <= 1000.0','resistencia_cabo(1.72e-8, a, 2.0) <= resistencia_cabo(1.72e-8, a, 1.0)',['resistencia_cabo']),
34:('a: float','1.0 <= a <= 440.0','corrente_curto(a, 2.0) <= corrente_curto(a, 1.0)',['corrente_curto']),
36:('a: float','0.8 <= a <= 1.2','potencia_ativa(a, 1.0, 0.1, 0.0) == 0.0',['potencia_ativa']),
37:('a: float','0.0 <= a <= 1200.0','energia_diaria(ajustar_temperatura(potencia_painel(a, 2.0, 0.2), 85.0), 5.0) >= 0.0',['energia_diaria','ajustar_temperatura','potencia_painel']),
40:('a: float','0.0 <= a <= 1.0','-a <= referencia_senoidal(a, 60.0, 0.0, 0.0) <= a',['referencia_senoidal'])}
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def corrected(n,s):
    if n==21:
        old='return 2.0 * (vm - 2.0 * queda_diodo) / math.pi'; new='return 2.0 * max(0.0, vm - 2.0 * queda_diodo) / math.pi'
    else:
        old='    ib = corrente_base(vcc, 0.7, rb)\n    ic = corrente_coletor(beta, ib)'; new='    ib = max(0.0, corrente_base(vcc, 0.7, rb))\n    ic = min(corrente_coletor(beta, ib), max(0.0, (vcc - 0.2) / rc))'
    if s.count(old)!=1: raise ValueError('correction anchor mismatch')
    return s.replace(old,new)
def model(n,s):
    sig,domain,prop,names=P[n]; tree=ast.parse(s)
    nodes=[x for x in tree.body if isinstance(x,(ast.Import,ast.ImportFrom)) or isinstance(x,ast.FunctionDef) and x.name in names]
    assert {x.name for x in nodes if isinstance(x,ast.FunctionDef)}==set(names)
    return '\n\n'.join(ast.get_source_segment(s,x) for x in nodes)+f'\n\ndef verificar({sig}):\n    if {domain}:\n        assert {prop}\n'
def main():
    root=Path(__file__).resolve().parent.parent; os.chdir(root)
    for cmd in ['esbmc','z3','timeout','/usr/bin/time','/usr/bin/python3']:
        if not shutil.which(cmd): raise SystemExit('Missing: '+cmd)
    manifest=root/'documentacao/manifesto.csv'; rows=list(csv.DictReader(manifest.open(encoding='utf-8-sig')))
    assert len(rows)==40 and {int(r['id']) for r in rows if r['classe_referencia']=='sem_mutacao'}==set(P)
    def audit():
        for r in rows:
            for folder,key in [('originais','sha256_original'),('lote_inicial','sha256_lote_inicial')]:
                assert sha(root/folder/r['arquivo'])==r[key],r['arquivo']
    audit(); dest=root/'resultados'/('CE03-E_'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')); dest.mkdir(parents=True)
    shutil.copy2(__file__,dest/'script_executado.py'); shutil.copy2(manifest,dest/'manifesto.csv')
    for tool in ['esbmc','z3','/usr/bin/python3']:
        p=subprocess.run([tool,'--version'],capture_output=True,text=True); (dest/(Path(tool).name+'_version.txt')).write_text(p.stdout+p.stderr)
    results=[]; diagnostics=[]
    for r in rows:
        n=int(r['id']); name=r['arquivo']
        if n not in P: continue
        source=(root/'originais'/name).read_text(); variants=[('sem_mutacao',source)]
        if n in (21,23): variants.append(('corrigido_proposto',corrected(n,source)))
        for variant,s in variants:
            folder=dest/f'P{n:02d}'/variant; folder.mkdir(parents=True)
            base=folder/name; base.write_text(s); m=folder/'modelo.py'; m.write_text(model(n,s)); compile(m.read_text(),str(m),'exec')
            cmd=['/usr/bin/time','-f','real_s=%e\nuser_s=%U\nsys_s=%S\nrss_kib=%M','-o',str(folder/'recursos.txt'),'timeout','-k','5s','60s','esbmc','--python','/usr/bin/python3','--z3','--function','verificar','--assign-param-nondet',str(m)]
            (folder/'comando.txt').write_text(shlex.join(cmd)+'\n'); start=time.monotonic()
            with (folder/'stdout.log').open('wb') as out,(folder/'stderr.log').open('wb') as err: p=subprocess.run(cmd,stdout=out,stderr=err)
            elapsed=time.monotonic()-start; log='\n'.join((folder/f).read_text(errors='replace') for f in ['stdout.log','stderr.log']); code=p.returncode
            if code==0 and 'VERIFICATION SUCCESSFUL' in log: status='SUCCESS'
            elif code==1 and 'VERIFICATION FAILED' in log: status='FAIL'
            elif code==124: status='TIMEOUT'
            elif code==137: status='SIGKILL_CAUSA_INDETERMINADA'
            elif code in (134,139): status='SIGABRT' if code==134 else 'SIGSEGV'
            else: status='INCONCLUSIVO_TOOL_ERROR'
            metrics=dict(line.split('=',1) for line in (folder/'recursos.txt').read_text().splitlines() if '=' in line)
            record=dict(id=f'P{n:02d}',variante=variant,arquivo=name,status=status,codigo_saida=code,duracao_s=elapsed,**metrics,dominio=P[n][1],propriedade=P[n][2],sha256_base=sha(base),sha256_modelo=sha(m),evidencias=str(folder.relative_to(root)))
            results.append(record); (folder/'resultado.json').write_text(json.dumps(record,indent=2)); print(record['id'],variant,status,round(elapsed,2),flush=True)
            if status!='SUCCESS': diagnostics.append(json.dumps(record,ensure_ascii=False)+'\n'+log[:30000])
            with (dest/'resultados_ce03_e.csv').open('w',newline='') as f: w=csv.DictWriter(f,fieldnames=list(results[0])); w.writeheader(); w.writerows(results)
    audit(); (dest/'resultados_ce03_e.json').write_text(json.dumps(results,indent=2)); (dest/'diagnosticos_ce03_e.txt').write_text('\n\n'.join(diagnostics)); (dest/'resumo_ce03_e.json').write_text(json.dumps({'total':len(results),'por_variante':{v:dict(Counter(r['status'] for r in results if r['variante']==v)) for v in ['sem_mutacao','corrigido_proposto']},'timeout_s':60},indent=2)); (dest/'evidencias_sha256.txt').write_text(''.join(f'{sha(p)}  {p.relative_to(dest)}\n' for p in sorted(dest.rglob('*')) if p.is_file())); print('DIRETORIO_FINAL=',dest)
if __name__=='__main__': main()
