from pathlib import Path
import json,hashlib
r=Path(__file__).resolve().parents[1]
freeze=json.loads((r/'STUDY_FREEZE.json').read_text())['files']
for f,h in freeze.items():
 if f.startswith('upstream/') and not (r/f).exists():continue
 assert hashlib.sha256((r/f).read_bytes()).hexdigest()==h,f
for f,h in json.loads((r/'SCIENTIFIC_SEAL.json').read_text()).items():assert hashlib.sha256((r/f).read_bytes()).hexdigest()==h,f
records=[json.loads(s) for s in (r/'first-results/records.jsonl').read_text().splitlines()]
assert json.loads((r/'site/data.json').read_text())==records
assert len(records)==243 and len({x['id'] for x in records})==243
assert len({x['benchmark'] for x in records})==27
assert sum(x['released_pushdown']['comparison']['equal_row_bag'] for x in records)==176
assert sum(x['integration_repair']['comparison']['equal_row_bag'] for x in records)==221
assert json.loads((r/'qa/independent-validation.json').read_text())['passed']
print('Saved evidence, available frozen sources and exact runtime projection checked')
