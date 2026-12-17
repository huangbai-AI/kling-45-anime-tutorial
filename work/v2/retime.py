from pathlib import Path as P
import json,subprocess as sp
D=P('work/v2/ui')
marks=[[1.45,2.18,3.41,4.58],[1.38,1.67,2.91,3.75,5.49,6.53,6.83],[1.28,2.28,3.12,4.18,5.36],[1.45,2.29,2.6,3.38,4.22,5.29,5.84,6.59,6.9,7.36,7.77]]
data=json.loads((D/'times-original.json').read_text())
rows=json.load(open('work/v2/timeline.json'))['clips']
for k,pts in zip(data,marks):
 row=next(r for r in rows if r['id']==k);n=round(row['duration']*30)
 assert n/30>pts[-1]
 data[k]={'frames':n,'marks':[[s,q] for s,(_,q) in zip(pts,data[k]['marks'],strict=True)]}
(D/'times.json').write_text(json.dumps(data,indent=1))
for k in data:
 sp.run(['node','render.mjs',k,'0','final'],check=True,cwd=D)
sp.run(['../../env/bin/python','verify.py'],cwd=D,check=True)
