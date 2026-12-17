import cv2 as cv, numpy as np, json
from pathlib import Path
p=Path('work/v2')
d=json.load(open(p/'timeline.json'));cap=cv.VideoCapture('outputs/成片.mp4')
frames=round(cap.get(cv.CAP_PROP_FRAME_COUNT))
indices=sorted({0,frames-1}|{round((s['start']+s['end'])*15) for s in d['subs']}|{round(s['start']*30)+i for s in d['clips'] if s['path'].endswith('.mp4') for i in [1,round(s['duration']*30)-3]})
snaps=[]
for i in range(frames):
 ok,img=cap.read()
 assert ok
 if i in indices:
  a=cv.resize(img,(168,224),interpolation=cv.INTER_AREA)
  cv.putText(a,str(round(i/30,2)),(3,15),cv.FONT_HERSHEY_SIMPLEX,.45,(255,255,255),1,cv.LINE_AA)
  snaps.append(a)
print(frames,len(snaps))
for j in range(0,len(snaps),30):
 arr=snaps[j:j+30]
 while len(arr)%6:arr.append(np.zeros_like(arr[0]))
 cv.imwrite(str(p/f'q{j}.jpg'),np.vstack([np.hstack(arr[i:i+6]) for i in range(0,len(arr),6)]))
