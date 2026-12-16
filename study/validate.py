"""Re-execute pinned source text with independent extraction and row-bag assessment."""
from pathlib import Path
import collections,contextlib,hashlib,io,json,math,sys,time
import numpy as np
import pandas as pd
R=Path(__file__).resolve().parents[1]


def key(value):
 if value is None or value is pd.NA:return ('missing',)
 if isinstance(value,(bool,np.bool_)):return ('boolean',bool(value))
 if isinstance(value,(int,np.integer)):return ('numeric',int(value),1)
 if isinstance(value,(float,np.floating)):
  if math.isnan(value):return ('missing',)
  a,b=float(value).as_integer_ratio();return ('numeric',a,b)
 return ('string',str(value))


def rowbag(frame):
 cols=tuple(sorted(str(c) for c in frame.columns));f=frame.copy();f.columns=list(map(str,f.columns))
 return cols,collections.Counter(tuple(key(r[c]) for c in cols) for r in f.to_dict('records'))


def complete_keys(df,out,key_column):
 existing={row[key_column]:row for row in out.to_dict('records')};cols=list(out.columns);data=[]
 for group in dict.fromkeys(df[key_column].tolist()):
  record=existing.get(group)
  data.append([group if c==key_column else bool(record[c]) if record is not None else False for c in cols])
 return pd.DataFrame(data,columns=cols)


def main():
 assert not (R/'qa/independent-validation.json').exists(),'Preserve first independent validation receipt'
 execution=json.loads((R/'first-results/execution.json').read_text());assert execution['state']=='complete','No validation on incomplete collection'
 saved=[json.loads(line) for line in (R/'first-results/records.jsonl').read_text().splitlines()];assert len(saved)==243
 sys.path.insert(0,str(R/'upstream/benchmarks/pandas'))
 start=time.time();checked=0;summary=collections.Counter();independent=[]
 for record in saved:
  name=record['benchmark'];path=R/'upstream/benchmarks/pandas'/f'{name}.py';text=path.read_text();assert hashlib.sha256(path.read_bytes()).hexdigest()==record['source_sha256']
  setup,rest=text.split('t0 = time.perf_counter()',1);before,rest=rest.split('runtime = time.perf_counter() - t0',1)
  after=rest.split('t0_pre = time.perf_counter()',1)[1].split('runtime_pre = time.perf_counter() - t0_pre',1)[0]
  setup=setup.replace('rows=100_000_000',f"rows={record['rows_requested']}").replace('seed=42',f"seed={record['seed']}").replace('if os.path.exists(parquet_path):','if False:')
  setup='\n'.join(line for line in setup.splitlines() if 'df.to_parquet(' not in line)
  fixed=after
  if name.startswith('20Nov_'):fixed=fixed.replace('out_pre = df_pre.merge(out_pre,','out_pre = df.merge(out_pre,')
  if name=='Ada1_4':fixed=fixed.replace("out_pre = out_pre[(out_pre['semester_count'] > 1) & (out_pre['in_1_or_2_count'] >= 2)]",'')
  if name.startswith(('Chicago_','Flaredown1_')):
   col='Titles' if name.startswith('Chicago_') else 'user_id'
   insert=f"out_pre = complete_keys(df, out_pre, {col!r})\n"
   if 'filtered_pre =' in fixed:fixed=fixed.replace('filtered_pre =',insert+'filtered_pre =',1)
   else:fixed+='\n'+insert
  output='filtered_pre' if 'filtered_pre =' in after else 'out_pre';env={'__name__':'__independent_validation__','complete_keys':complete_keys};frames={};states={}
  try:
   with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):exec(compile(setup,'<independent-source-setup>','exec'),env)
   for arm,source in [('original',before),('released_pushdown',after),('integration_repair',fixed)]:
    work=dict(env)
    try:
     with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):exec(compile(source,'<independent-source-pipeline>','exec'),work)
     frames[arm]=work['filtered' if arm=='original' else output].copy();states[arm]='complete'
    except Exception as e:states[arm]='error';assert record[arm]['state']=='error';assert record[arm]['error'].split(':')[0]==type(e).__name__
   assert record['state']=='complete'
   row={'id':record['id'],'original_state':states['original']}
   for arm in states:assert states[arm]==record[arm]['state'],(record['id'],arm)
   for arm,frame in frames.items():assert len(frame)==record[arm]['rows'],(record['id'],arm,'row count')
   if 'original' in frames:
    a,x=rowbag(frames['original'])
    for arm in ['released_pushdown','integration_repair']:
     if arm in frames:
      b,y=rowbag(frames[arm]);eq=a==b and x==y;miss=sum((x-y).values());extra=sum((y-x).values());c=record[arm]['comparison'];assert eq==c['equal_row_bag'] and miss==c['missing_row_instances'] and extra==c['extra_row_instances'],(record['id'],arm,'bag assessment');row[arm]={'equal':eq,'missing':miss,'extra':extra};summary[arm+('_equal' if eq else '_mismatch')]+=1
     else:summary[arm+'_error']+=1
   else:summary['original_error']+=1
  except Exception as e:
   if record['state']!='setup_error':raise
   assert record['error'].split(':')[0]==type(e).__name__;row={'id':record['id'],'setup_error':type(e).__name__};summary['setup_error']+=1
  independent.append(row);checked+=1;print('Independently checked',checked,'/243',flush=True)
 result={'passed':True,'rows_checked':checked,'scope':'Fresh pinned source re-execution with textual extraction rather than collector AST, independent group completion and typed row-bag arithmetic; all243 datasets. No collector imports.','counts':dict(summary),'seconds':time.time()-start,'source_scale_or_synthesis_replication':False,'cases':independent}
 (R/'qa/independent-validation.json').write_text(json.dumps(result,indent=2)+'\n');print('Independent validation complete',flush=True)
if __name__=='__main__':main()
