"""Summarize the unchanged terminal collection and independent replay."""
from pathlib import Path
import collections,hashlib,json
R=Path(__file__).resolve().parents[1]

def main():
 execution=json.loads((R/'first-results/execution.json').read_text());assert execution['state']=='complete'
 validation=json.loads((R/'qa/independent-validation.json').read_text());assert validation['passed'] and validation['rows_checked']==243
 rows=[json.loads(s) for s in (R/'first-results/records.jsonl').read_text().splitlines()];assert len(rows)==243
 for f,h in json.loads((R/'STUDY_FREEZE.json').read_text())['files'].items():assert hashlib.sha256((R/f).read_bytes()).hexdigest()==h,f
 counts=collections.Counter();benchmarks={};fix=loss=0
 for x in rows:
  b=benchmarks.setdefault(x['benchmark'],collections.Counter())
  for arm in ['released_pushdown','integration_repair']:
   if x['state']!='complete' or x['original']['state']!='complete' or x[arm]['state']!='complete':counts[arm+'_unassessed']+=1;b[arm+'_unassessed']+=1;continue
   equal=x[arm]['comparison']['equal_row_bag'];label='equal' if equal else 'mismatch';counts[arm+'_'+label]+=1;b[arm+'_'+label]+=1
   if x['original']['rows']==0 and x[arm]['rows']==0:counts[arm+'_both_empty']+=1
  a=x['released_pushdown'].get('comparison',{}).get('equal_row_bag');c=x['integration_repair'].get('comparison',{}).get('equal_row_bag')
  fix+=a is False and c is True;loss+=a is True and c is False
 summary={'dataset_executions':243,'benchmarks':27,'counts':dict(counts),'paired_fixes':fix,'paired_regressions':loss,'per_benchmark':{k:dict(v) for k,v in benchmarks.items()},'independently_reexecuted':True,'authored_scaled_inputs':True,'population_confidence_interval':None,'scope':'Pinned released pandas integration expressions under scaled generator; not full Pusharoo synthesis or source100millionrow performance replication','timing_claim':'Descriptive only; no timing inference during concurrent molecular work'}
 path=R/'analysis';assert not path.exists(),'Preserve first analysis';path.mkdir();(path/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
 names=['first-results/records.jsonl','first-results/execution.json','first-results/summary.json','qa/independent-validation.json','analysis/summary.json']
 (R/'SCIENTIFIC_SEAL.json').write_text(json.dumps({f:hashlib.sha256((R/f).read_bytes()).hexdigest() for f in names},indent=2)+'\n')
 print(json.dumps({k:v for k,v in summary.items() if k!='per_benchmark'},indent=2))
if __name__=='__main__':main()
