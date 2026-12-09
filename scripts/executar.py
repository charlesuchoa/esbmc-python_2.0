#!/usr/bin/env python3
"""Executor auditavel. Nao infere que uma execucao equivale a verificacao formal."""
import argparse, csv, datetime, hashlib, json, os, pathlib, shlex, subprocess, sys, time
ROOT=pathlib.Path(__file__).resolve().parents[1]

def main():
 p=argparse.ArgumentParser()
 p.add_argument('--ferramenta',required=True,choices=['python','esbmc','crosshair','mopsa','nagini'])
 p.add_argument('--conjunto',default='lote_inicial',choices=['originais','lote_inicial','corrigidos'])
 p.add_argument('--id',default='todos',help='01..40 ou todos')
 p.add_argument('--timeout',type=int,default=60)
 p.add_argument('--config',default=str(ROOT/'config'/'ambientes.json'))
 a=p.parse_args()
 config=json.loads(pathlib.Path(a.config).read_text())
 spec=config[a.ferramenta]
 if not spec.get('habilitado'): sys.exit(f'Ferramenta {a.ferramenta} desabilitada: configurar caminho e argumentos antes de executar.')
 files=sorted((ROOT/a.conjunto).glob('[0-9][0-9]_*.py'))
 if a.id!='todos': files=[f for f in files if f.name.startswith(a.id.zfill(2)+'_')]
 if not files: sys.exit('Nenhum arquivo correspondente.')
 dest=ROOT/'resultados'/a.ferramenta/a.conjunto;dest.mkdir(parents=True,exist_ok=True)
 manifest=dest/'execucoes.csv'
 fields=['data_utc','ferramenta','conjunto','arquivo','sha256','comando','timeout_s','duracao_s','codigo_saida','status_operacional','stdout','stderr','metadados']
 for f in files:
  command=[arg.replace('{arquivo}',str(f)) for arg in spec['comando']]
  stamp=datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
  prefix=dest/(f.stem+'__'+stamp)
  meta={'data_utc':stamp,'ferramenta':a.ferramenta,'conjunto':a.conjunto,'arquivo':str(f),'sha256':hashlib.sha256(f.read_bytes()).hexdigest(),'comando_argv':command,'comando_shell':shlex.join(command),'timeout_s':a.timeout,'cwd':str(ROOT),'ambiente':spec.get('ambiente',{}),'python_executor':sys.version,'config':str(pathlib.Path(a.config).resolve())}
  env=os.environ.copy();env.update(spec.get('ambiente',{}))
  start=time.monotonic()
  try:
   result=subprocess.run(command,cwd=ROOT,env=env,capture_output=True,text=True,errors='replace',timeout=a.timeout)
   stdout,stderr,code=result.stdout,result.stderr,result.returncode
   status='concluido'
  except subprocess.TimeoutExpired as ex:
   stdout=ex.stdout or b'';stderr=ex.stderr or b''
   if isinstance(stdout,bytes):stdout=stdout.decode(errors='replace')
   if isinstance(stderr,bytes):stderr=stderr.decode(errors='replace')
   code=124;status='timeout'
  except OSError as ex:
   stdout='';stderr=str(ex);code=127;status='erro_execucao'
  duration=round(time.monotonic()-start,6)
  stdoutfile=pathlib.Path(str(prefix)+'.stdout.log');stderrfile=pathlib.Path(str(prefix)+'.stderr.log');metafile=pathlib.Path(str(prefix)+'.json')
  stdoutfile.write_text(stdout);stderrfile.write_text(stderr)
  meta.update({'duracao_s':duration,'codigo_saida':code,'status_operacional':status,'stdout':str(stdoutfile),'stderr':str(stderrfile)})
  metafile.write_text(json.dumps(meta,indent=2,ensure_ascii=False))
  record={k:meta.get(k,'') for k in fields};record.update({'comando':meta['comando_shell'],'metadados':str(metafile)})
  exists=manifest.exists()
  with manifest.open('a',newline='') as fp:
   w=csv.DictWriter(fp,fieldnames=fields);w.writeheader() if not exists else None;w.writerow(record)
  print(f'{f.name}: {status}, exit={code}, {duration:.3f}s | {metafile}')
 print('OBS: exit code nao determina sozinho defeito detectado, prova, falso alarme ou suporte.')
if __name__=='__main__':main()
