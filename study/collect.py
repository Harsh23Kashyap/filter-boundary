"""Record the complete frozen scaled pandas census, retaining errors as outcomes."""
from pathlib import Path
import collections,contextlib,hashlib,io,json,os,platform,subprocess,sys,time,traceback
import numpy as np
import pandas as pd
from adapter import split,execute,complete_indicator_groups
R=Path(__file__).resolve().parents[1]
UPSTREAM='c49d5f0ac8aac2beeccecba47876efb541c2030f'


def canonical(value):
 if value is None or value is pd.NA:return ['null']
 if isinstance(value,(bool,np.bool_)):return ['bool',bool(value)]
 if isinstance(value,(int,np.integer)):return ['number',str(int(value)),1]
 if isinstance(value,(float,np.floating)):
  if np.isnan(value):return ['null']
  n,d=float(value).as_integer_ratio()
  return ['number',str(n),d]
 return ['text',str(value)]


def bag(frame):
 columns=sorted(str(c) for c in frame.columns)
 assert len(columns)==len(set(columns)),'Duplicate output column names'
 frame=frame.copy();frame.columns=[str(c) for c in frame.columns];frame=frame[columns]
 records=[json.dumps([canonical(v) for v in row],sort_keys=True,separators=(',',':')) for row in frame.itertuples(index=False,name=None)]
 return columns,collections.Counter(records)


def signature(frame):
 c,b=bag(frame);payload=json.dumps([c,sorted(b.items())],separators=(',',':')).encode()
 return {'columns':c,'rows':len(frame),'sha256':hashlib.sha256(payload).hexdigest()}


def compare(original,candidate):
 a,x=bag(original);b,y=bag(candidate)
 missing=x-y;extra=y-x
 return {'equal_row_bag':a==b and x==y,'same_columns':a==b,'missing_row_instances':sum(missing.values()),'extra_row_instances':sum(extra.values()),'first_missing_rows':list(missing.items())[:3],'first_extra_rows':list(extra.items())[:3],'candidate':signature(candidate)}


def main():
 freeze=json.loads((R/'STUDY_FREEZE.json').read_text())
 for name,h in freeze['files'].items():assert hashlib.sha256((R/name).read_bytes()).hexdigest()==h,name
 assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=R/'upstream',text=True).strip()==UPSTREAM
 out=R/'first-results';assert not out.exists(),'Never overwrite first collection';out.mkdir()
 manifest=json.loads((R/'INPUTS.json').read_text());started=time.time();records=[]
 sys.path.insert(0,str(R/'upstream/benchmarks/pandas'))
 receipt={'state':'running','planned':243,'completed':0,'started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'environment':{'python':platform.python_version(),'numpy':np.__version__,'pandas':pd.__version__},'timings_are_descriptive_under_concurrent_molecular_work':True}
 (out/'execution.json').write_text(json.dumps(receipt,indent=2)+'\n')
 for benchmark in manifest['benchmarks']:
  path=R/benchmark['path']
  for count in manifest['row_counts']:
   for seed in manifest['seeds']:
    record={'id':f'{path.stem}-n{count}-seed{seed}','benchmark':path.stem,'source_sha256':benchmark['sha256'],'rows_requested':count,'seed':seed,'state':'started'}
    try:
     setup,before,after,repaired,output=split(path,count,seed)
     env={'__name__':'__bounded_study__','complete_indicator_groups':complete_indicator_groups}
     with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):execute(setup,env)
     record['input']=signature(env['df']);mask=env['predicate'](env['df']);record['prefilter_rows']=int(mask.sum());record['input_groups']=None
     frames={}
     for arm,tree in [('original',before),('released_pushdown',after),('integration_repair',repaired)]:
      work=dict(env);t=time.perf_counter()
      try:
       with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):execute(tree,work)
       frames[arm]=work['filtered' if arm=='original' else output].copy()
       record[arm]={'state':'complete','seconds':time.perf_counter()-t,**signature(frames[arm])}
      except Exception as e:record[arm]={'state':'error','error':type(e).__name__+': '+str(e),'seconds':time.perf_counter()-t}
     if 'original' in frames:
      for arm in ['released_pushdown','integration_repair']:
       if arm in frames:record[arm]['comparison']=compare(frames['original'],frames[arm])
     record['state']='complete'
    except Exception as e:record['state']='setup_error';record['error']=type(e).__name__+': '+str(e)
    records.append(record)
    with (out/'records.jsonl').open('a') as f:f.write(json.dumps(record,allow_nan=False)+'\n')
    receipt['completed']=len(records);receipt['elapsed_seconds']=time.time()-started;(out/'execution.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print('Recorded',len(records),'of243',flush=True)
    if time.time()-started>3600:raise TimeoutError('Frozen3600secondcollectionbudget')
 assert len(records)==243
 receipt['state']='complete';receipt['elapsed_seconds']=time.time()-started;(out/'execution.json').write_text(json.dumps(receipt,indent=2)+'\n')
 print('Terminal complete; outcomes remain in saved records',flush=True)
if __name__=='__main__':main()
