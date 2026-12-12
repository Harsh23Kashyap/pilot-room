from pathlib import Path
import numpy as np,json,gzip,hashlib,sys
ROOT=Path(__file__).resolve().parents[1]
ENVS=['conference','bedroom','office'];GAINS=[.5,1.,2.];PHASES=[0,30,90,180];KS=[1,4,8,16];SELECTORS=['hash','predicted-energy','spatial'];ESTIMATORS=['phase-only','complex-LS']
def complex_array(rows,key):return np.array([complex(*r[key]) for r in rows])
def select(rows,order,pred,k,method):
 ids=[r['id'] for r in rows];idx={rid:i for i,rid in enumerate(ids)}
 if method=='hash':return [idx[rid] for rid in order[:k]]
 if method=='predicted-energy':return sorted(range(len(rows)),key=lambda i:(-abs(pred[i]),ids[i]))[:k]
 chosen=[idx[order[0]]];pos=np.array([r['position'] for r in rows])
 while len(chosen)<k:
  candidates=[i for i in range(len(rows)) if i not in chosen];chosen.append(min(candidates,key=lambda i:(-min(np.linalg.norm(pos[i]-pos[j]) for j in chosen),ids[i])))
 return chosen

def estimate(pred,obs,method):
 cross=np.vdot(pred,obs)
 if method=='phase-only':return np.exp(1j*np.angle(cross)) if abs(cross)>0 else 1+0j
 denom=np.vdot(pred,pred).real
 if denom<=1e-30:raise ValueError('Degenerate calibration energy')
 return cross/denom

def observed_targets(env,pool_target,gain,phase,seed,noisy):
 factor=gain*np.exp(1j*np.deg2rad(phase));target=factor*pool_target;key=f'{env}:{gain}:{phase}:{seed}';rng=np.random.default_rng(int.from_bytes(hashlib.sha256(key.encode()).digest()[:8],'little'));sigma=np.sqrt(np.mean(abs(target)**2)/100/2);noise=sigma*(rng.normal(size=len(target))+1j*rng.normal(size=len(target))) if noisy else np.zeros(len(target),complex);return target+noise

def run():
 output=[]
 for env in ENVS:
  d=json.loads((ROOT/f'results/first-predictions/{env}.json').read_text());pool=[r for r in d['rows'] if r['partition']=='pool'];test=[r for r in d['rows'] if r['partition']=='test'];p=complex_array(pool,'fine');t=complex_array(test,'fine');h=complex_array(pool,'target');truth=complex_array(test,'target');selections={(m,k):select(pool,d['pool_order'],p,k,m) for m in SELECTORS for k in KS}
  for gain in GAINS:
   for phase in PHASES:
    target=gain*np.exp(1j*np.deg2rad(phase))*truth;energy=float(np.sum(abs(target)**2))
    for noisy in [False,True]:
     for seed in range(10):
      obs=observed_targets(env,h,gain,phase,seed,noisy)
      for selector in SELECTORS:
       for k in KS:
        ix=selections[selector,k]
        for estimator in ESTIMATORS:
         alpha=estimate(p[ix],obs[ix],estimator);err=abs(alpha*t-target)**2;output.append({'environment':env,'gain':gain,'phase':phase,'noisy':noisy,'noise_seed':seed,'selector':selector,'k':k,'estimator':estimator,'pilot_ids':[pool[i]['id'] for i in ix],'alpha':[float(alpha.real),float(alpha.imag)],'error2':err.tolist(),'target_energy':energy,'nmse':float(err.sum()/energy)})
      err=abs(t-target)**2;output.append({'environment':env,'gain':gain,'phase':phase,'noisy':noisy,'noise_seed':seed,'selector':'none','k':0,'estimator':'raw','pilot_ids':[],'alpha':[1.,0.],'error2':err.tolist(),'target_energy':energy,'nmse':float(err.sum()/energy)})
  print(env,'calibration evaluations complete',flush=True)
 return {'schema':'pilot-room-calibration-v1','records':output}
if __name__=='__main__':
 p=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'results/first-calibration.json.gz'
 if p.exists():raise SystemExit('Refusing overwrite')
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(gzip.compress((json.dumps(run(),sort_keys=True,separators=(',',':'))+'\n').encode(),mtime=0));print('All calibration evaluations complete',flush=True)
