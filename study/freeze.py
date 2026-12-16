"""Run technical fixtures and freeze inputs before any scientific execution."""
import json,hashlib,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1]
import adapter,collect
import pandas as pd,numpy as np
paths=sorted(p for p in (R/'upstream/benchmarks/pandas').glob('*.py') if p.name!='datasynth.py');assert len(paths)==27
for p in paths:
 for m in adapter.split(p,2000,42)[:4]:compile(m,'<technical-compile-only>','exec')
a=pd.DataFrame({'key':['a','a','b'],'yes':[True,False,False]});o=pd.DataFrame({'key':['a'],'M':[True],'F':[False]});c=adapter.complete_indicator_groups(a,o,'key');assert list(c.key)==['a','b'] and list(c.M)==[True,False]
assert collect.compare(pd.DataFrame({'a':[1,1]}),pd.DataFrame({'a':[1.0,1.0]}))['equal_row_bag']
assert not collect.compare(pd.DataFrame({'a':[1,1]}),pd.DataFrame({'a':[1]}))['equal_row_bag']
assert not collect.compare(pd.DataFrame({'a':[1]}),pd.DataFrame({'a':[True]}))['equal_row_bag']
assert collect.compare(pd.DataFrame({'a':[None]}),pd.DataFrame({'a':[np.nan]}))['equal_row_bag']
(R/'qa/technical-check.json').write_text(json.dumps({'passed':True,'compiled_source_programs_without_executing':27,'authored_technical_fixtures':['Boolean missing-group completion','numeric int/float equivalence','duplicate multiplicity','Boolean not numeric','null equivalence'],'scientific_outputs_inspected':False,'first_ast_compile_failures_preserved':'qa/technical-first-failure.txt'},indent=2)+'\n')
(R/'INPUTS.json').write_text(json.dumps({'benchmarks':[{'path':str(p.relative_to(R)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths],'row_counts':[2000,8000,32000],'seeds':[42,20261216,20261217],'planned':243,'generator_sha256':hashlib.sha256((R/'upstream/benchmarks/pandas/datasynth.py').read_bytes()).hexdigest()},indent=2)+'\n')
d=json.loads((R/'READING_PROGRESS.json').read_text());d['upstream_read']=['README.md','synthesizer/dune-project']+[str(p.relative_to(R/'upstream')) for p in paths]+['benchmarks/pandas/datasynth.py'];d['upstream_partial_read']=[];(R/'READING_PROGRESS.json').write_text(json.dumps(d,indent=2)+'\n')
files=['PROTOCOL.md','INPUTS.json','study/adapter.py','study/collect.py','study/freeze.py','SOURCE_READING.md','READING_PROGRESS.json','qa/technical-check.json','qa/technical-first-failure.txt','qa/requirements-resolved.txt','upstream/benchmarks/pandas/datasynth.py']+[str(p.relative_to(R)) for p in paths]
assert not (R/'STUDY_FREEZE.json').exists(),'Do not overwrite freeze'
(R/'STUDY_FREEZE.json').write_text(json.dumps({'planned':243,'scientific_collection_started':False,'files':{f:hashlib.sha256((R/f).read_bytes()).hexdigest() for f in files}},indent=2)+'\n')
print('Technical fixtures pass;243case protocol frozen before measurement')
