from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader
from pathlib import Path
from PIL import Image
import pymupdf as pdf,cv2,numpy as np
r=Path("work/broll/raw")
for i,k in enumerate(["55-Regular","85-Bold"]):fm.registerFont(TTFont(str(i),str(Path.home()/'Library/Fonts'/f'AlibabaPuHuiTi-3-{k}.ttf')))
fn='outputs/可灵动漫案例与提示词.pdf';c=Canvas(fn,pagesize=(600,800));c.setTitle('黄白 · 可灵动漫案例与提示词')
def txt(x,y,t,s=17,b=0,col='#e9edef'):
 c.setFillColor(col);c.setFont(str(b),s);c.drawString(x,800-y,t)
def para(y,t):
 s=''
 for a in t:
  if fm.stringWidth(s+a,'0',17)>507 and a not in '。，、）”！':
   txt(40,y,s);y+=27;s=''
  s+=a
 if s:txt(40,y,s);y+=27
 return y
def page(t):
 c.setFillColor('#121417');c.rect(0,0,600,800,fill=1,stroke=0)
 txt(40,49,'黄白    /    可灵 4.5',16,1,'#94f94f');txt(518,49,'%02d'%c.getPageNumber(),16,1);txt(38,105,t,34,1)
def pic(im,y,h=292):
 c.drawImage(ImageReader(im),40,800-y-h,520,h,preserveAspectRatio=True)
def fr(m,t):
 v=cv2.VideoCapture(str(r/(m+'.mp4')));v.set(0,t*1000);return Image.fromarray(v.read()[1][:,:,::-1])
page('冰火夺钻');pic(fr('ice',39.1),139)
txt(40,484,'先把打斗的原因画出来',24,1)
para(530,'我把钻石放在正中间，火娃从左边伸手，冰娃从右边扑过来。你看第一帧，就知道两个人在抢什么。')
para(638,'写动作时，先给一个人出招，再写另一个人怎么躲。比如火球贴着地面扑过来，冰娃一脚踩在水上，脚下结出冰轨，贴着火球滑过去。');c.showPage()
page('把四张图拼成一张首帧');pic(Image.open(next(r.glob('森林*.png'))),136)
for i,(a,b) in enumerate([('左上','开场。固定两人的站位、钻石和神庙。'),('右上','道具。让模型看清吊桥、拉杆和宝石的形状。'),('左下','火娃变身。火焰从蜡油盔甲的缝隙里冒出来。'),('右下','冰娃变身。肩膀和胸口都能看见冰晶的切面。')]):
 txt(40,490+i*58,a,18,1,'#9bff52');txt(103,490+i*58,b,17)
c.showPage()
page('这个锅，我不背');pic(fr('boss',22.6),136)
txt(40,487,'把一句话变成看得见的动作',23,1)
para(537,'老板把锅甩给员工，我就让一口比整栋楼还大的黑锅从天上砸下来。先给远景，让你看清锅有多大，再切到员工的手，看他怎么把锅顶回去。')
para(660,'你可以试试这组词。超低机位，锅底迅速遮住整片天空，手掌碰到锅底的一瞬间切黑白冲击帧，下一拍回到彩色。');c.showPage()
im=Image.open(r/'styles.png')
for i in range(0,7,2):
 page('七套动漫风格提示词')
 for j in range(2):
  k=i+j
  if k>=7:break
  y=235+902*k;pic(im.crop((48,y,1748,y+897)),145+300*j,274)
 c.showPage()
s=next(r.glob('*txt')).read_text()
page('冰火夺钻  /  完整提示词');y=153
for l in s.splitlines():
 if not l.strip():continue
 a=''
 for ch in l.strip():
  if fm.stringWidth(a+ch,'0',17)>505 and ch not in '。，、）”！':
   if y>748:c.showPage();page('冰火夺钻  /  完整提示词');y=153
   txt(40,y,a);y+=27;a=''
  a+=ch
 if y>748:c.showPage();page('冰火夺钻  /  完整提示词');y=153
 txt(40,y,a);y+=39
c.save()
d=pdf.open(fn);print(len(d));imgs=[]
for i,p in enumerate(d):
 pm=p.get_pixmap(matrix=pdf.Matrix(2.4,2.4));m=np.frombuffer(pm.samples,np.uint8).reshape(pm.height,pm.width,3)[:,:,::-1]
 if i<4:cv2.imwrite('work/broll/raw/page%d.jpg'%i,m)
 imgs.append(cv2.resize(m,(150,200),interpolation=3))
while len(imgs)%5:imgs.append(imgs[-1]*0)
cv2.imwrite('work/book.jpg',np.vstack([np.hstack(imgs[i:i+5]) for i in range(0,len(imgs),5)]))
