"""核对四条示意片的文件属性、时间、完整解码和审阅材料。"""
from pathlib import Path
import hashlib, json, os, subprocess
os.chdir(Path(__file__).resolve().parent)
def run(*args):
    return subprocess.check_output(list(map(str,args)), text=True)
timing=json.loads(Path('times.json').read_text())
shots=[
 ('视频模型','展开模型选项，指向并点选 Kling 4.5 Preview，菜单收起后显示已选名称。',['model4frame.png','model.png','home.png']),
 ('样片模式','同一画质弹层中点 480p 样片，再切回 1080p。',['resolution.png','fullHD45.png']),
 ('首尾帧','关键帧模式下推近并框选首帧与尾帧，最后锁定并点首帧。',['frame.png','home.png']),
 ('提示词','展示已放入的首帧拼图，按图号用途、分段动作、高速运动残影、黑白冲击帧依次键入和高亮。',['reference.png','home.png'])
]
records=[]
info={}
for i,(keyword,action,refs) in enumerate(shots,1):
    key='U'+str(i)
    dest=Path('../../outputs/broll')/(key+'.mp4')
    if key not in timing:continue
    frames=timing[key]['frames']
    assert all(Path(x).is_file() for x in refs)
    records.append(dict(id=key,keyword=keyword,action=action,duration=round(frames/30,6),timing=timing[key],type='产品界面说明动画',presentation='纯画面。操作是唯一焦点，整体画幅底部 20% 留给字幕。',size=[1440,1920],sources=refs,path=str(dest)))
    streams=json.loads(run('ffprobe','-v','error','-show_streams','-of','json',dest))['streams']
    assert len(streams)==1
    fmt=streams[0]
    assert [fmt[k] for k in ('width','height','codec_name','pix_fmt','avg_frame_rate','nb_frames')]==[1440,1920,'h264','yuv420p','30/1',str(frames)]
    assert abs(float(fmt['duration'])-frames/30)<.001
    data=dest.read_bytes()
    assert 0<data.index(b'moov')<data.index(b'mdat')
    digest=hashlib.sha256(data).hexdigest()
    run('ffmpeg','-v','error','-xerror','-i',dest,'-f','null','-')
    evidence=sorted(Path('review').glob(key+'-*/evidence.json'))[-1]
    assert json.loads(evidence.read_text())['source_sha256']==digest
    info[key]=dict(sha256=digest,frames=frames,duration=float(fmt['duration']),size=[1440,1920],fps=30,codec='H.264 yuv420p',faststart=True,sound=False,decoded=True,review=str(evidence.parent/'index.html'),montage=f'{key}-final.png')
Path('shots.json').write_text(json.dumps(records,ensure_ascii=False,indent=2))
Path('verification.json').write_text(json.dumps(info,ensure_ascii=False,indent=2))
print(json.dumps(info,ensure_ascii=False,indent=2))
