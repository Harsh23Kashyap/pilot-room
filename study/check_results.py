"""Independent numpy audit; no inference/calibration module imports."""
from pathlib import Path
import json,gzip,hashlib,cmath,math
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
for seal in ['RUN_FREEZE.json','FIRST_RESULTS.json']:
 for name,h in json.loads((ROOT/seal).read_text()).items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==h,(seal,name)
first=json.loads(gzip.decompress((ROOT/'results/first-calibration.json.gz').read_bytes()));assert len(first['records'])==18000;contexts={};receiver_count=0
for env in ['conference','bedroom','office']:
 d=np.load(ROOT/f'data/{env}.npz',allow_pickle=False);r=json.loads((ROOT/f'results/first-predictions/{env}.json').read_text());rows=r['rows'];assert len(rows)==len(d['pool'])+len(d['test']);pool=[a for a in rows if a['partition']=='pool'];test=[a for a in rows if a['partition']=='test'];ids=d['ids'].tolist();ordered=sorted(ids[-math.floor(len(ids)*.2):],key=lambda i:(hashlib.sha256(f'{env}:{i}'.encode()).hexdigest(),i));assert ordered[:len(ordered)//2]==d['pool'].tolist() and ordered[len(ordered)//2:]==d['test'].tolist();assert {a['id'] for a in pool}==set(d['pool']) and {a['id'] for a in test}==set(d['test']);assert not {a['id'] for a in pool}&{a['id'] for a in test}
 for a in rows:
  i=ids.index(a['id']);np.testing.assert_array_equal(a['position'],d['positions'][i]);z=np.complex64(d['cfr'][i]);assert a['target']==[float(z.real),float(z.imag)];assert np.isfinite(a['coarse']+a['fine']).all();seed=int.from_bytes(hashlib.sha256(f'{env}:{a["id"]}:pilot-room-v1'.encode()).digest()[:4],'little')%(2**31);assert a['seed']==seed
  pts=d['last_points'][d['offsets'][i]:d['offsets'][i+1]];dirs=pts-d['positions'][i];dirs=dirs/np.linalg.norm(dirs,axis=1)[:,None].astype(np.float32);np.testing.assert_array_equal(dirs,a['known_directions']);assert len(a['cast_directions'])==len(dirs)+10;np.testing.assert_allclose(np.linalg.norm(a['cast_directions'],axis=1),1,atol=1e-6);receiver_count+=1
 pred=np.array([complex(*a['fine']) for a in pool]);truth=np.array([complex(*a['target']) for a in pool]);t_pred=np.array([complex(*a['fine']) for a in test]);t_truth=np.array([complex(*a['target']) for a in test]);pids=[a['id'] for a in pool];pos=np.array([a['position'] for a in pool]);selection={}
 for k in [1,4,8,16]:
  selection['hash',k]=[pids.index(i) for i in d['pool'][:k]];selection['predicted-energy',k]=sorted(range(len(pool)),key=lambda i:(-abs(pred[i]),pids[i]))[:k];chosen=[pids.index(int(d['pool'][0]))]
  while len(chosen)<k:
   unchosen=set(range(len(pool)))-set(chosen);scores={i:min(float(np.dot(pos[i]-pos[j],pos[i]-pos[j])) for j in chosen) for i in unchosen};chosen.append(sorted(unchosen,key=lambda i:(-scores[i],pids[i]))[0])
  selection['spatial',k]=chosen
 contexts[env]=(pool,pred,truth,t_pred,t_truth,selection)
seen=set();noise_cache={};outcome_count=0
for row in first['records']:
 env=row['environment'];g=row['gain'];phase=row['phase'];noisy=row['noisy'];seed=row['noise_seed'];selector=row['selector'];k=row['k'];estimator=row['estimator'];key=(env,g,phase,noisy,seed,selector,k,estimator);assert key not in seen;seen.add(key);assert g in [.5,1.,2.] and phase in [0,30,90,180] and isinstance(noisy,bool) and seed in range(10)
 pool,p,h,tp,th,selections=contexts[env];factor=g*cmath.exp(1j*phase*math.pi/180);target=factor*th
 if estimator=='raw':assert selector=='none' and k==0 and row['pilot_ids']==[];alpha=1+0j
 else:
  assert selector in ['hash','predicted-energy','spatial'] and k in [1,4,8,16] and estimator in ['phase-only','complex-LS'];ix=selections[selector,k];assert row['pilot_ids']==[pool[i]['id'] for i in ix]
  nk=(env,g,phase,noisy,seed)
  if nk not in noise_cache:
   baseline=factor*h;rng=np.random.default_rng(int.from_bytes(hashlib.sha256(f'{env}:{g}:{phase}:{seed}'.encode()).digest()[:8],'little'));sd=math.sqrt(float(np.mean(abs(baseline)**2))/200);noise=sd*(rng.normal(size=len(h))+1j*rng.normal(size=len(h))) if noisy else np.zeros(len(h),complex);noise_cache[nk]=baseline+noise
  obs=noise_cache[nk];cross=sum(complex(p[i]).conjugate()*complex(obs[i]) for i in ix);energy=sum(abs(complex(p[i]))**2 for i in ix);assert energy>1e-30;alpha=cross/energy if estimator=='complex-LS' else cmath.exp(1j*cmath.phase(cross)) if cross else 1+0j
 np.testing.assert_allclose(row['alpha'],[alpha.real,alpha.imag],rtol=1e-10,atol=1e-12);squared=(alpha.real*tp.real-alpha.imag*tp.imag-target.real)**2+(alpha.real*tp.imag+alpha.imag*tp.real-target.imag)**2;np.testing.assert_allclose(row['error2'],squared,rtol=1e-9,atol=1e-14);den=float(sum(abs(z)**2 for z in target));assert abs(row['target_energy']-den)<=1e-10*max(den,1e-20);assert abs(row['nmse']-float(squared.sum()/den))<1e-8*max(1,row['nmse']);outcome_count+=len(target)
(ROOT/'results/verification.json').write_text(json.dumps({'passed':True,'receivers':receiver_count,'calibration_records':len(seen),'test_squared_errors':outcome_count,'independent':'numpy and scalar-complex operations; no study inference/calibration imports','scope':'Recorded source model outputs and calibration; fresh checkpoint inference separately verified'},indent=2)+'\n');print('All',len(seen),'records,',outcome_count,'test errors and',receiver_count,'receiver identities pass independent checks.')
