from pathlib import Path
import json,gzip,hashlib
root=Path(__file__).resolve().parents[1];out=root/'website/data'
records=json.loads(gzip.decompress((root/'results/first-calibration.json.gz').read_bytes()))['records'];groups={}
for r in records:
 key=f"{r['environment']}-{r['gain']:g}-{r['phase']}-{int(r['noisy'])}"
 groups.setdefault(key,[]).append(r)
for key,rows in groups.items():(out/f'{key}.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
for env in ['conference','bedroom','office']:
 r=json.loads((root/f'results/first-predictions/{env}.json').read_text())
 (out/f'{env}.json').write_text(json.dumps({k:r[k] for k in ['environment','rows','source_settings','pool_order','test_order']},separators=(',',':'))+'\n')
(out/'summary.json').write_bytes((root/'results/summary.json').read_bytes())
(root/'website/FINDINGS.md').write_bytes((root/'FINDINGS.md').read_bytes())
print(len(groups),'stress bundles, three room projections and full summary')
