import numpy as np, soundfile as sf,scipy.signal as sig,json,sys,re,pathlib
P=pathlib.Path
r=48000
s=json.load(open("source.json"));parts=json.load(open("prompts.json"))
subs=[None]+[l.split('|') for l in open("split.txt").read().splitlines()]
norm=lambda u:re.sub(r'[^A-Za-z0-9一-龥]','',u)
for i,line in enumerate(subs[1:],1):
 assert norm(''.join(line))==norm(s[i]),(i,line)
 assert all(len(k)<=13 for k in line)
seq=[];marks=[];sections=[];t=0
data=json.load(open('edit.json'))
for i,(key,offsets,cuts,tailgap) in enumerate(data):
 a,b=parts[i]['a'],parts[i]['b']
 paths=list(P(key+'/原始').glob('*.wav'))
 y,r0=sf.read(paths[0],always_2d=True)
 y=sig.resample_poly(y.mean(axis=1),r,r0)
 nz=y[np.abs(y)>10**(-43/20)]
 level=20*np.log10(np.mean(nz**2)**.5)
 peak=20*np.log10(np.max(abs(y)))
 g=min(-20.5-level,-1.0-peak)
 print(f'{key} {len(y)/r:.3f} | rms {level:.1f} | peak {peak:.1f} | gain {g:.1f} | post {level+g:.1f}')
 y*=10**(g/20)
 chunks=[]
 start=0
 def piece(x):
  if not len(x):return
  x=x.copy()
  n=min(len(x)//2,int(.006*r))
  if n:
   x[:n]*=np.linspace(0,1,n)
   x[-n:]*=np.linspace(1,0,n)
  chunks.append(x)
 for u,v in cuts:
  assert start<=u<v<=len(y)/r,(key,u,v)
  piece(y[round(start*r):round(u*r)])
  start=v
 piece(y[round(start*r):])
 chunks.append(np.zeros(round(tailgap*r)))
 x=np.concatenate(chunks)
 def sec(u):
  return round(t+u-sum(min(v-u0,max(0,u-u0)) for u0,v in cuts),3)
 indices=[(idx,w) for idx in range(a,b+1) for w in subs[idx]]
 assert len(indices)==len(offsets),(key,len(indices),len(offsets),indices)
 for j,((idx,w),raw) in enumerate(zip(indices,offsets)):
  when=sec(raw) if j else round(t,3)
  if idx!=a and w==subs[idx][0] or j==0: sections.append(dict(start=when,text=s[idx]))
  marks.append(dict(start=when,text=w))
 seq.append(x);t+=len(x)/r
all_audio=np.concatenate(seq)
for group in (marks,sections):
 for j,q in enumerate(group):
  q['end']=group[j+1]['start'] if j+1<len(group) else round(t,3)
  if group is marks:print(f"{q['start']:6.3f}  {q['end']-q['start']:4.2f}  {q['text']}")
  assert q['end']>q['start']
print('duration',t,'rms',20*np.log10(np.mean(all_audio**2)**.5),'peak',20*np.log10(np.max(abs(all_audio))))
if len(data)==10:
 assert len(sections)==19
 assert norm(''.join(a['text'] for a in marks))==norm(''.join(s[1:]))
 sf.write('../../outputs/黄白口播.wav',all_audio,r,subtype='PCM_24')
 for name,group in [('subs',marks),('sections',sections)]:
  json.dump(group,open(name+'.json','w'),ensure_ascii=False,indent=2)
else:sf.write('trial.wav',all_audio,r,subtype='PCM_24')
