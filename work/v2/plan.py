import json,sys,subprocess as sp,math
from pathlib import Path as P
V=P('work/v2');A=V/'voice';O=P('outputs/v2');B=P('outputs/broll')
demo='test' in sys.argv
read=lambda p:json.loads(P(p).read_text())
save=lambda p,x:P(p).write_text(json.dumps(x,ensure_ascii=False,indent=2))
S=read((P('work/voice') if demo else A)/'sections.json');words=read((P('work/voice') if demo else A)/'subs.json')
def q(t):return round(60*t)/60
def dur(f):
 return float(sp.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(f)]))
T=[0,98/30]
voice=[];subs=[];chap=[]
assert len(S)==19
for i,s in enumerate(S,1):
 p=A/'clips'/('%02d.wav'%i)
 d=q(dur(p) if not demo else s['end']-s['start'])
 voice.append(dict(path=str(p.resolve()),start=T[i],duration=d,volume=1.0,offset=0))
 for x in words:
  if s['start']-.002<=x['start']<s['end']-.002:
   text=x['text'].replace('保持的特别好','保持得特别好')
   t=q(T[i]+x['start']-s['start'])
   y={1:.86,3:.235,9:.86,11:.50,13:.195,14:.823,16:.908,19:.86}.get(i,.835)
   subs.append(dict(start=t,end=q(T[i]+min(d,x['end']-s['start'])),text=text,y=y,font_size=9.45,line=i))
 T.append(q(T[i]+d))
assert len(subs)==len(words)
for j,r in enumerate(subs):
 if j+1<len(subs) and abs(r['end']-subs[j+1]['start'])<.05:r['end']=subs[j+1]['start']
 if r['end']>T[r['line']+1]:r['end']=T[r['line']+1]
T[20]=q(T[20]+.25)
for i,j,k in [(0,6,'开场与自我介绍'),(6,9,'1.定风格'),(9,14,'2.选模型'),(14,17,'3.参考图'),(17,20,'结尾')]:
 chap.append(dict(name=k,start=T[i],end=T[j]))
def word(text):return next(x['start'] for x in subs if text in x['text'])
rows=[];shots=[]
star=next((V/'stars').glob('*1080p.mp4'));ice=P('work/broll/raw/ice.mp4')
def add(id,a,b,path=None,vol=0,offset=0,take=None,**props):
 path=path or (B/(id+'.mp4'));a,b=q(a),q(b)
 assert path.is_file(),path
 d=q(b-a);assert d>0
 item=dict(id=id,path=str(path.resolve()),start=a,duration=d,volume=vol,offset=offset,**props)
 if path.suffix=='.mp4':
  if take=='live':assert d+offset<=dur(path)
  else:item['take']=take or round(dur(path)*30)/30
  speed=item.get('take',d)/d
  if speed>1.26 or speed<.79:print('复核速度',id,speed)
 rows.append(item)
 shots.append(dict(id=id,start=a,end=b,file=item['path'],cue=[s['text'] for s in subs if s['start']<b and s['end']>a]))
def ui(n,a,b):
 id='U'+str(n);add(id,a,b,O/'ui'/(id+'.mp4'))
add('open',0,T[1],vol=1.24)
add('hook',T[1],T[2],vol=.15)
add('good',T[2],T[3],ice,.22,26.98,'live')
mid=word('一眼假')
for i,(a,b) in enumerate([(T[3],mid),(mid,T[4])],1):add('slop'+str(i),a,b,O/'配画'/('反例%d.mp4'%i))
step=word('其实就三步')+.23
for i in range(3):
 id='步骤'+str(i+1);add(id,step+i*.333,step+(i+1)*.333 if i<2 else T[5],B/(id+'.png'))
for j,id in enumerate(['bad','ink','style','models'],6):add(id,T[j],T[j+1])
cut=q(T[11]-.84)
ui(1,T[10],cut);add('preview',cut,T[11],star,.17,2.51,'live')
add('compare',T[11],T[12])
wide=word('大场面');hold=word('还支持')
add('fight',T[12],wide,vol=.27,take=2.2)
add('wide',wide,hold,star,.22,19.65,'live')
add('duration',hold,T[13],B/'fight.mp4',.24,3.334,2.70)
ui(2,T[13],T[14]);ui(3,T[14],T[15])
cut=word('就能生成')
add('puzzle',T[15],cut,O/'配画/拼图入框.mp4')
add('result',cut,T[16],vol=.21)
cut=word('就会很有张力')
ui(4,T[16],cut)
add('impact',cut,T[17],star,.22,21.19,'live')
for r in subs:
 if r['start']>=cut and r['line']==16:r['y']=.835
add('book',T[17],T[18])
add('close',T[19],T[20],vol=.032)
plan=dict(duration=T[20],chapters=chap,photo=str(P('outputs/黄白静帧.png').resolve()),clips=rows+voice,subs=subs)
print('全片',T[-1],len(rows),len(voice),len(subs))
for x in rows:print(x['id'],round(x['start'],2),round(x['duration'],2),round(x.get('take',x['duration'])/x['duration'],3))
save(V/('test-plan.json' if demo else 'timeline.json'),plan)
if not demo:
 save(V/'shots.json',shots)
 def stamp(t):
  n=round(t*1000);return '%02d:%02d:%02d,%03d'%(n//3600000,n//60000%60,n//1000%60,n%1000)
 (O/'黄白教程-分章修订.srt').write_text(''.join('%d\n%s --> %s\n%s\n\n'%(j,stamp(r['start']),stamp(r['end']),r['text']) for j,r in enumerate(subs,1)))
