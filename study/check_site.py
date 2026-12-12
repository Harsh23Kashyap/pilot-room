from pathlib import Path
import json,gzip,hashlib
root=Path(__file__).resolve().parents[1]
for seal in ['RUN_FREEZE.json','FIRST_RESULTS.json','ANALYSIS_SEAL.json']:
 for name,digest in json.loads((root/seal).read_text()).items():assert hashlib.sha256((root/name).read_bytes()).hexdigest()==digest,(seal,name)
records=json.loads(gzip.decompress((root/'results/first-calibration.json.gz').read_bytes()))['records'];actual=[]
for p in sorted((root/'website/data').glob('*-*-*.json')):actual.extend(json.loads(p.read_text()))
key=lambda r:(r['environment'],r['gain'],r['phase'],r['noisy'],r['noise_seed'],r['selector'],r['k'],r['estimator'])
assert sorted(actual,key=key)==sorted(records,key=key)
for env in ['conference','bedroom','office']:
 r=json.loads((root/f'results/first-predictions/{env}.json').read_text());w=json.loads((root/f'website/data/{env}.json').read_text())
 assert w=={k:r[k] for k in ['environment','rows','source_settings','pool_order','test_order']}
assert (root/'website/data/summary.json').read_bytes()==(root/'results/summary.json').read_bytes()
print('All18000 public records,662 receiver projections and full summary match sealed science')
