"""Recompute primary aggregates from sealed records using scalar sums."""
from pathlib import Path
import gzip,json,hashlib
import numpy as np
root=Path(__file__).resolve().parents[1]
for seal in ['FIRST_RESULTS.json','ANALYSIS_SEAL.json']:
 for name,h in json.loads((root/seal).read_text()).items():
  assert hashlib.sha256((root/name).read_bytes()).hexdigest()==h
records=json.loads(gzip.decompress((root/'results/first-calibration.json.gz').read_bytes()))['records']
summary=json.loads((root/'results/summary.json').read_text());delta=[];samples=[]
for room in summary['primary']['rooms']:
 env=room['environment'];groups={}
 for selector in ['hash','predicted-energy','spatial']:
  rows=sorted([r for r in records if r['environment']==env and r['gain']==1 and r['phase']==90 and r['noisy'] and r['k']==8 and r['estimator']=='complex-LS' and r['selector']==selector],key=lambda r:r['noise_seed'])
  assert len(rows)==10
  groups[selector]=rows
  metric=sum(sum(r['error2'])/r['target_energy'] for r in rows)/10
  label={'hash':'hash','predicted-energy':'guided','spatial':'spatial'}[selector]
  np.testing.assert_allclose(metric,room[label+'_mean_nmse'],rtol=1e-12)
 a=groups['predicted-energy'];b=groups['hash'];n=len(a[0]['error2'])
 mean_a=np.array([sum(r['error2'][i] for r in a)/10 for i in range(n)])
 mean_b=np.array([sum(r['error2'][i] for r in b)/10 for i in range(n)])
 pred=json.loads((root/f'results/first-predictions/{env}.json').read_text())
 energy=np.array([r['target'][0]**2+r['target'][1]**2 for r in pred['rows'] if r['partition']=='test'])
 d=sum(mean_a-mean_b)/sum(energy);delta.append(d);samples.append((mean_a-mean_b,energy))
 assert sum(mean_a<mean_b)==room['mean_location_error_lower']
 assert sum(mean_a>mean_b)==room['mean_location_error_higher']
 np.testing.assert_allclose(d,room['guided_minus_hash_nmse'],rtol=1e-12)
np.testing.assert_allclose(sum(delta)/3,summary['primary']['macro_nmse_difference'],rtol=1e-12)
rng=np.random.default_rng(20261214);rep=[0.]*2000
for differences,energy in samples:
 for i in range(2000):
  ix=rng.integers(0,len(energy),len(energy))
  rep[i]+=sum(differences[j] for j in ix)/sum(energy[j] for j in ix)/3
np.testing.assert_allclose(np.quantile(rep,[.025,.975]),summary['primary']['stratified_test_location_bootstrap_95pct'],rtol=1e-12)
assert len(summary['secondary'])==1800
for item in summary['secondary']:
 keys=['environment','gain','phase','noisy','selector','k','estimator']
 values=[r['nmse'] for r in records if all(r[k]==item[k] for k in keys)]
 assert len(values)==10
 np.testing.assert_allclose(sum(values)/10,item['mean_nmse'],rtol=1e-12)
(root/'results/summary-verification.json').write_text(json.dumps({'passed':True,'primary_rooms':3,'bootstrap_draws':2000,'secondary_groups':1800,'method':'Independent scalar aggregation and sequential bootstrap draws from sealed raw records'},indent=2)+'\n')
print('Primary, bootstrap interval and all1800 secondary groups independently verified')
