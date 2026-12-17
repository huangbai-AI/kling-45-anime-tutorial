from render import *
import wave
Q=lambda x: round(x*30)/30
def save(n,d):Path(n).write_text(json.dumps(d,ensure_ascii=False,indent=2))
def read(n):return json.load(open(n))
pre=Q(3.267)
final=Path('work/voice/sections.json').exists()
folder='work/voice/' if final else 'work/'
S=read(folder+'sections.json');subs=read(folder+'subs.json')
T=[0]+[Q(v['start']+pre) for v in S]+[Q(S[-1]['end']+pre)]
def word(w):
 return Q(pre+next(a['start'] for a in subs if w in a['text']))
if final:T[-1]+=0.333333333333
A=[];shots=[];spec={}
def add(n,b,e,t,vol=0):
 b=Q(b);e=Q(e);dur=Q(e-b)
 f=(O/(n+('.png' if n.startswith('步骤') else '.mp4'))).resolve()
 isui=n.startswith('U')
 if n!='A':
  A.append(dict(path=str(f),start=b,duration=dur,offset=0,volume=vol))
  if f.suffix=='.mp4':spec[n]=round(dur*30)
 else:f=Path('outputs/黄白静帧.png').resolve()
 cur=[s['text'] for s in subs if Q(s['start']+pre)<e and Q(s['end']+pre)>b]
 orig=src(n)
 shots.append(dict(id=n+str(len(shots)) if n=='A' else n,start=b,duration=dur,cue=cur,purpose=t,mode='官网界面代码示意' if isui else ('案例原片剪辑' if orig else ('口播静帧' if n=='A' else '配画动效与包装')),presentation='本人' if n=='A' or f.suffix=='.png' else '全幅配画',presentationReason=t,focus=t,camera='等比重构，主体居中，操作联动' if not orig else '横版保留全宽与分镜或跟焦等比裁切',safeArea='字幕在画面高度82%附近，重点在上方',source=orig or ('work/ui' if isui else 'work/broll/raw 或原人物照'),sourceAspect='1888x1072' if orig else '3:4合成',success=t+'，字幕不遮挡关键位置',file=str(f)))
add('open',0,pre,'冰火争钻，分镜与实片对应',1.30)
for j,(n,ex,v) in enumerate([('hook','巨锅压下，搭配原始分镜',.18),('good','打斗冲击与火焰',.29),('slop','反例快切',0)],1): add(n,T[j],T[j+1],ex,v)
step=word('其实就三步')+.43
add('A',T[4],step,'本人出镜承诺')
for i in range(3):add('步骤'+str(i+1),step+i*.33,step+(i+1)*.33 if i<2 else T[5],'真人叠加三步标题')
add('A',T[5],T[6],'本人自我介绍')
for i,n,t in [(6,'bad','放大反例脸，划掉笼统提示词'),(7,'ink','圈出线条光影与色彩'),(8,'style','浏览飞书七套真实风格卡'),(9,'models','三种模型对比')]:add(n,T[i],T[i+1],t)
add('U1',T[10],T[10]+6.1,'选中 Kling 4.5 Preview')
add('preview',T[10]+6.1,T[11],'直接看动作结果',.22)
add('compare',T[11],T[12],'《这个锅我不背》开场和后段对照')
add('fight',T[12],T[13],'高速打斗与45秒原声',.38)
if len(S)>15:
 add('U2',T[13],T[14],'从480p样片到1080p')
 add('U3',T[14],T[15],'点选首尾帧入口')
 cut=word('就能生成')
 add('puzzle',T[15],cut,'设定图与首帧拼合，再落入首帧入口')
 add('result',cut,T[16],'拼图对应开场原片',.28)
 cut=word('就会很有张力')
 add('U4',T[16],cut,'指明图片用途与动作时间线，强调残影和冲击帧')
 add('impact',cut,T[17],'冲击瞬间回到原片',.34)
if final:
 add('book',T[17],T[18],'滚动展示本地案例与提示词文档')
 add('A',T[18],T[19],'本人告别')
 add('close',T[19],T[20],'看社畜反击，最后定格',.16)
 A.append(dict(path=str(Path('outputs/黄白口播.wav').resolve()),start=pre,duration=math.floor(S[-1]['end']*60)/60,offset=0,volume=1))
 for s in subs:s.update(text=s['text'].replace('保持的特别好','保持得特别好'),start=Q(s['start']+pre),end=Q(s['end']+pre))
 save('work/timeline.json',dict(duration=Q(T[-1]),photo=str(Path('outputs/黄白静帧.png').resolve()),clips=A,subs=subs))
 save('work/broll/shots.json',shots)
 def tm(v):
  x=round(v*1000);return '%02d:%02d:%02d,%03d'%(x//3600000,x//60000%60,x//1000%60,x%1000)
 Path('outputs/黄白口播-成片时间.srt').write_text(''.join(f"{i+1}\n{tm(s['start'])} --> {tm(s['end'])}\n{s['text']}\n\n" for i,s in enumerate(subs)))
print(spec,flush=True)
save('work/spec.json',spec)
if 'render' in sys.argv:
 badges()
 for n,frames in spec.items():
  if n.startswith('U'):continue
  f=O/(n+'.mp4')
  if f.exists():
   v=c.VideoCapture(str(f));q=v.get(c.CAP_PROP_FRAME_COUNT);v.release()
   if q==frames and n not in sys.argv: continue
  render(n,frames/30)
