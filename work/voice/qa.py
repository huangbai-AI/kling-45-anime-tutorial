import json, numpy as np, soundfile as sf,sys
name=sys.argv[1] if len(sys.argv)>1 else '../../outputs/黄白口播.wav'
y,r=sf.read(name)
if name.startswith('../'):
 for key in ['subs','sections']:
  s=json.load(open(key+'.json'))
  assert s[0]['start']==0 and abs(s[-1]['end']-len(y)/r)<.001
  assert all(l['end']==m['start'] for l,m in zip(s,s[1:]))
  print(key,len(s),max(len(l['text']) for l in s),min(round(l['end']-l['start'],3) for l in s))
w=int(r*.005)
z=10*np.log10(1e-14+(y[:len(y)//w*w].reshape(-1,w)**2).mean(1))
for th in [-40,-50]:
 inds=np.flatnonzero(z<th)
 runs=[(g[0]/200,(g[-1]+1)/200) for g in np.split(inds,np.flatnonzero(np.diff(inds)>1)+1) if len(g)>.25*200]
 print(th,' '.join('%.3f-%.3f'%t for t in runs))
