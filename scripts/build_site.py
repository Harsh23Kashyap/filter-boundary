from pathlib import Path
import json,hashlib,shutil
r=Path(__file__).resolve().parents[1]
m=json.loads((r/'SITE_MANIFEST.json').read_text())['files']
assert set(m)=={str(p.relative_to(r/'site')) for p in (r/'site').rglob('*') if p.is_file()}
for n,h in m.items():assert hashlib.sha256((r/'site'/n).read_bytes()).hexdigest()==h,n
if (r/'_site').exists():shutil.rmtree(r/'_site')
shutil.copytree(r/'site',r/'_site')
print('Explicit runtime package verified')
