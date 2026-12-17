import cv2 as c,numpy as np,sys,json,math,glob,subprocess as sp,os
from PIL import Image, ImageDraw,ImageFont
from functools import lru_cache
from pathlib import Path
c.setNumThreads(2)
R=Path('work/broll/raw');O=Path('outputs/broll')
W,H=1440,1920
G='#a6ff4a';B=(74,255,166);font=str(Path.home()/'Library/Fonts/AlibabaPuHuiTi-3-95-ExtraBold.ttf')
def ease(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
def pop(x):return 1-(1-min(1,max(0,x)))**4
def blend(a,b,p):return a+(b-a)*p
@lru_cache(None)
def get(f):return c.imread(str(next(R.glob(f))))
def crop(a,w,h,x=.5,y=.5,z=1):
 q=max(w/a.shape[1],h/a.shape[0])*z
 return c.warpAffine(a,np.float32([[q,0,min(0,max(w-a.shape[1]*q,w/2-a.shape[1]*x*q))],[0,q,min(0,max(h-a.shape[0]*q,h/2-a.shape[0]*y*q))]]),(w,h),borderMode=c.BORDER_REPLICATE)
def paste(a,img,x,y,w=None,h=None):
 if w:
  w=round(w);h=round(h or w*img.shape[0]/img.shape[1]);img=c.resize(img,(w,h))
 h,w=img.shape[:2];x=round(x-w/2);y=round(y-h/2);u=max(x,0);v=max(y,0);b=min(x+w,W);d=min(y+h,H)
 if u>=b or v>=d:return
 p=img[v-y:d-y,u-x:b-x]
 if p.shape[2]==3:a[v:d,u:b]=p
 else:
  mask=p[:,:,3:4].astype(np.float32)/255
  a[v:d,u:b]=p[:,:,:3]*mask+a[v:d,u:b]*(1-mask)
@lru_cache(None)
def label(t,size=56,fg='#ffffff',bg=None):
 f=ImageFont.truetype(font,size);w=round(f.getlength(t))+int(1.15*size);h=round(1.65*size)
 im=Image.new('RGBA',(w,h));d=ImageDraw.Draw(im)
 if bg:d.rounded_rectangle((0,0,w-1,h-1),radius=h//4,fill=bg)
 d.text((w/2,h/2-3),t,font=f,anchor='mm',fill=fg,stroke_width=0 if bg else 3,stroke_fill='#101318')
 return np.asarray(im)[:,:,[2,1,0,3]]
def tag(a,x,y,t,size=54,active=True):
 paste(a,label(t,size,'#121413' if active else '#eeeeee',G if active else '#23252a'),x,y)
@lru_cache(None)
def base():
 y,x=np.mgrid[0:192:1,0:144:1]
 l=np.exp(-((x-32)**2+(y-47)**2)/1600)
 r=np.exp(-((x-125)**2+(y-50)**2)/1400)
 return c.resize(np.uint8(np.dstack([17+57*l+24*r,16+32*l+19*r,15+4*l+43*r])),(W,H))
@lru_cache(None)
def board(m):
 img=c.imread('冰火夺钻-无字分镜.png' if m=='ice' else '这个锅我不背-无字分镜.png')
 return img[2286:2846,87:1799]
def stripe(a,x,y,w,h,ratio):
 n=int(max(0,min(1,ratio))*w)
 if n>0:c.rectangle(a,(x,y),(x+n,y+h),B,-1)
def movie(m,t,d,v):
 a=base().copy();u=t/d
 if m in ['open','hook','fight','result','close']:
  k='ice' if m in ['open','fight','result'] else 'boss'
  if m=='result':
   paste(a,v,720,760,1440)
   paste(a,get('森林*.png'),720,1342,530)
   return a
  if m=='fight':
   if t<1.57:
    return crop(v,W,H,float(np.interp(t,[0,.32,.8,1.1,1.57],[.57,.63,.57,.55,.72])),.5)
   if t<3.31:return crop(v,W,H,float(np.interp(t,[1.57,1.9,2.35,2.55,2.92,3.08,3.31],[.74,.68,.63,.29,.22,.49,.56])),.5)
   paste(a,v,720,839,1440)
   tag(a,720,1374,'最长 45 秒',72)
   return a
  bb=board(k)
  if m=='open':
   z=pop(t/.45)
   paste(a,crop(v,W,round(1920-964*z),.50,.5),720,960-335*z)
  else:paste(a,crop(v,W,907),720,605)
  z=pop(t/.44)
  paste(a,bb,720,(1410 if m=="open" else 1304)+(820 if m=="open" else 70)*(1-z),1320)
  
  return a
 if m in ['good','impact','preview']:return crop(v,W,H,.49,.5)
 if m=='compare':
  j=pop(t/.48);y=round(blend(598,466,j))
  paste(a,crop(v[0],W,926,.46,.42,1.04+.63*ease(u)),720,y)
  paste(a,crop(v[1],W,980,.53,.428,1.02+.63*ease(u)),720,y+966)
  tag(a,191,y-286,'开场');tag(a,191,y+670,'后段')
  return a
 if m=='slop' or m=='bad':
  i=get('face.jpg')[74:405,525:918]
  if m=='slop' and u<.5:return crop(get('bad.jpg')[207:897,80:982],W,H,.59,.61,1.04+.17*u)
  if m=='slop':return crop(i,W,H,.51,.46,1.03+.28*(u-.5))
  z=pop((u-.43)/.28)
  paste(a,crop(i,1200,982,.5,.5,1.0+u*.24),720,694,1200+260*z)
  paste(a,label('动漫风'[:1+int(min(2,t*6))],85,'#eeeeee','#26292c'),720,1360)
  if u>.32:stripe(a,555,1350,330,12,pop((u-.32)/.14))
  return a
 if m=='style':
  im=get('styles.png')
  y=round((im.shape[0]-2395)*(.54*u+.46*ease((u-.06)/.93)))
  return c.resize(im[y:y+2395],(W,H))
 if m=='book':
  im=pages();y=round((im.shape[0]-1920)*(.15*u+.85*ease((u-.07)/.9)))
  return im[y:y+1920]
 if m=='models':
  for j,(f,title) in enumerate(zip(['trial_01*','trial_02*','trial_03*'],['Nano Banana','LibImage 2.6','Niji 8'])):
   x=pop((t-.64*j)/.61); cy=round(330+495*j)
   if x==0:continue
   cx=round(720+(1-x)*1440);im=get(f)
   paste(a,crop(im,1230,474,.5,.42,1+.055*ease(u)),cx,cy);tag(a,cx-410,cy-158,title,44,False)
  return a
 if m=='ink':
  im=get('trial_01*');items=[('线条','利落的深色轮廓',.314,.331),('光影','硬边赛璐璐阴影',.702,.27),('色彩','高饱和冷暖对比',.47,.54)]
  i=int(u>.315)+int(u>.45);title,word,x,y=items[i]
  v0=pop((u-[0,.315,.45][i])/.092)
  if i:
   x=blend(items[i-1][2],x,v0);y=blend(items[i-1][3],y,v0)
  p=pop((u-.69)/.27)
  paste(a,im,720,698,1440)
  cx=int(1440*x);cy=int(293+810*y)
  rad=int((172+60*v0)*(1-p))
  if rad>1:
   loc=crop(im,rad*2,rad*2,x,y,4.1)
   yy,xx=np.ogrid[-rad:rad,-rad:rad];mask=(xx*xx+yy*yy)<rad*rad
   a[cy-rad:cy+rad,cx-rad:cx+rad][mask]=loc[mask]
   c.circle(a,(cx,cy),rad,B,9,c.LINE_AA)
  for j,(tit,tx,*_) in enumerate(items):
   if j<=i:
    tag(a,355,1210+j*107,tit,50,i==j or p>.1)
    paste(a,label(tx,55),801,1210+j*107)
  return a
 if m=='puzzle':
  im=get('森林*.png');hh,ww=im.shape[:2];p=pop((u-.50)/.21);q=ease((u-.776)/.175)
  ui=screen()
  a=c.addWeighted(a,1-q,ui,q,0)
  if u<.14:a=c.addWeighted(ui,1-ease(u/.14),a,ease(u/.14),0)
  for j,(dx,dy) in enumerate([(-1,1),(1,1),(1,-1),(-1,-1)]):
   b=im[(dy+1)*hh//4:(dy+3)*hh//4,(dx+1)*ww//4:(dx+3)*ww//4]
   k=pop((u-[.01,.065,.117,.288][j])/.165)
   if k==0:continue
   sx=720+dx*334;sy=859+dy*188
   tx=[363,1077,1080,365][j];ty=[1142,1142,658,658][j]
   x=blend(blend(490,tx,k),sx,p);y=blend(blend(768,ty,k),sy,p)
   paste(a,b,blend(x,490+dx*83,q),blend(y,767+dy*47,q),blend(blend(682*k,669,p),167,q))
  if q>.98:c.rectangle(a,(322,665),(658,869),B,5,c.LINE_AA)
  if u>.13 and u<.75:tag(a,720,1450,'设定图' if u<.285 else ('开场分镜' if u<.5 else '首帧参考图'))
  return a
 raise Exception(m)
@lru_cache(None)
def pages():return np.vstack([get('page%d.jpg'%i) for i in range(4)])
@lru_cache(None)
def screen():return c.imread('work/ui/U3-100.png')
def badges():
 for n in range(1,4):
  a=Image.new('RGBA',(W,H));dr=ImageDraw.Draw(a)
  for j,t in enumerate(['定风格','选模型','参考图'][:n]):
   x=265+455*j
   dr.rounded_rectangle((x-210,1170,x+210,1320),45,fill='#0d1013ef',outline='#ffffff52',width=3)
   dr.text((x-135,1238),str(j+1).zfill(2),font=ImageFont.truetype(font,59),fill=G,anchor='mm')
   dr.text((x+50,1238),t,font=ImageFont.truetype(font,78),fill='white',anchor='mm')
  a.save(O/f'步骤{n}.png')
def src(m):
 return {'impact':('ice',9.79),'preview':('boss',2.15),'open':('ice',37.98),'close':('boss',26.72),'hook':('boss',21.93),'good':('ice',27.02),'fight':('ice',11.12),'result':('ice',.03),'compare':('boss',.12)}.get(m)
def stream(m,d):
 s=src(m)
 if not s:
  while 1:yield None
 k,t=s
 def frames(t):
  p=sp.Popen(['ffmpeg','-v','error','-threads','2','-ss',str(t),'-i',str(R/(k+'.mp4')),'-t',str(d),'-vf','fps=30','-pix_fmt','bgr24','-f','rawvideo','-'],stdout=sp.PIPE)
  for _ in range(round(30*d)):
   data=p.stdout.read(1888*1072*3)
   if data:b=np.frombuffer(data,np.uint8).reshape(1072,1888,3)
   yield b
  p.stdout.close();p.wait()
 if m=='close':
  for i,b in enumerate(frames(t)):
   if i<60:freeze=b
   yield freeze
 elif m=='compare':
  a=[]
  for tt in [.53,26.90]:
   cap=c.VideoCapture(str(R/'boss.mp4'));cap.set(0,tt*1000);a.append(cap.read()[1])
  for _ in range(round(d*30)):yield a
 else:yield from frames(t)
def render(m,d,check=False):
 print(m,d,flush=True);s=src(m);target=O/(m+'.mp4')
 args=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s','1440x1920','-r','30','-i','-']
 if s and m!='compare':
  args+=['-ss',str(s[1]),'-t',str(d),'-i',str(R/(s[0]+'.mp4')),'-map','0:v','-map','1:a','-c:a','aac','-b:a','224k','-af',f'afade=t=in:d=0.018,afade=t=out:st={max(0,d-.075)}:d=0.072']
 args+=['-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','h264_videotoolbox','-b:v','18M','-movflags','+faststart',str(target)]
 if not check:p=sp.Popen(args,stdin=sp.PIPE)
 snaps=[]
 for i,v in zip(range(round(d*30)),stream(m,d)):
  sample=i in [int(j*d*30) for j in (.12,.38,.61,.91)]
  if check and not sample:continue
  a=movie(m,i/30,d,v)
  if sample:snaps.append(c.resize(a,(225,300),interpolation=3))
  if not check:p.stdin.write(a.tobytes())
 if not check:p.stdin.close();assert not p.wait()
 c.imwrite('work/'+m+'.jpg',np.hstack(snaps))
if __name__=='__main__':
 badges()
 for p in sys.argv[1:]:
  m,d=p.split('=');render(m,float(d),'TEST' in os.environ)
