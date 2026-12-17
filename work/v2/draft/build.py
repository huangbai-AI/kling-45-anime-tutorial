"""可灵教程本地建稿。默认只在工作目录组装并核验，--install 只新增同名工程一次。"""
from pathlib import Path as P
import functools, json, math, os, shutil, subprocess as sp, sys, tempfile, time, uuid
from copy import deepcopy

BASE=P(__file__).resolve().parent
ROOT=P.home()/'Movies/JianyingPro/User Data/Projects/com.lveditor.draft'
TITLE='可灵4.5动漫教程-分章修订'
CANVAS=dict(width=2160,height=2880,ratio='3:4')
FPS=60
def load(p):return json.loads(P(p).read_bytes())
def encode(o):return json.dumps(o,ensure_ascii=False,separators=(',',':'),allow_nan=False)
def write(p,o):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('x',encoding='utf8') as f:f.write(encode(o))
def uid():return str(uuid.uuid4()).upper()
def us(t):return round(t*1e6)
def on_grid(t):return us(round(t*FPS)/FPS)
def check(test,why):
    if not test:raise ValueError(why)

T=load(BASE/'format.json')
def doc(name,length,ts):
    d=deepcopy(T['doc'])
    d.update(name=name,id=uid(),duration=length,create_time=ts,update_time=ts,canvas_config=CANVAS.copy(),fps=float(FPS))
    d['config']['combination_max_index']=1
    return d
def track(kind,label):return dict(id=uid(),type=kind,name=label,attribute=0,flag=0,is_default_name=False,segments=[])
def timer(a,b):return dict(start=a,duration=b-a)
def put(d,k,obj):
    d['materials'][k].append(obj)
    return obj['id']
@functools.lru_cache(None)
def probe(path):
    info=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height,duration:stream_side_data=rotation:format=duration','-of','json',str(path)]))
    v=next((s for s in info['streams'] if s['codec_type']=='video'),{})
    a=next((s for s in info['streams'] if s['codec_type']=='audio'),{})
    image=path.suffix.lower() in ('.jpg','.png','.jpeg','.webp')
    if image:check(v,'图片不可读')
    if not v:check(a,'音频不可读')
    w,h=v.get('width',0),v.get('height',0)
    if any(i.get('rotation',0)%180 for i in v.get('side_data_list',[])):w,h=h,w
    check(not v or w*h>0,f'需要全幅 3:4，{path.name} {w}×{h}')
    length=10800_000_000 if image else us(float((v or a).get('duration') or info['format']['duration']))
    return ('photo' if image else 'video' if v else 'audio'),w,h,length,bool(a)

def media(path,folder):
    # 优先在同一磁盘克隆，避免占用双份空间，并保证工程不依赖工作区临时文件。
    folder.mkdir(parents=True,exist_ok=True)
    target=folder/path.name
    if target.exists():raise FileExistsError(target)
    if sp.run(['/bin/cp','-c',str(path),str(target)],stderr=sp.DEVNULL).returncode:
        shutil.copyfile(path,target)
    check(path.stat().st_size==target.stat().st_size>0,'素材克隆不完整')
    return target

def glyphs(text):return sum(1 if ord(c)>127 or c in 'MW@' else .36 if c in ' .il' else .63 for c in text)

def chapter(plan,name,ts,origin,length,stage,assets,main):
    sub=doc(name,length,ts)
    specs=[('video','黄白照片（可替换）'),('video','配画'),('text','口播字幕'),('audio','黄白配音')]
    tracks=sub['tracks']=[track(*pair) for pair in specs]

    rows=[dict(path=plan['photo'],start=origin/1e6,duration=length/1e6,offset=0,volume=0)]+sorted(plan['clips'],key=lambda r:r['start'])
    for i,row in enumerate(rows):
        path=P(row['path']).resolve(strict=True)
        kind,w,h,duration,audio=probe(path)
        check(i or kind=='photo','缺少主轨照片')
        slot=0 if not i else 3 if kind=='audio' else 1
        a=on_grid(row['start'])-origin;b=on_grid(row['start']+row['duration'])-origin;off=us(row.get('offset',0))
        span=min(us(row['take']) if 'take' in row else b-a,duration-off)
        rate=span/(b-a) if 'take' in row else 1.
        check(0.5<=rate<=1.8 and 0<=a<b<=length and off>=0 and span>0 and ('take' in row or off+b-a<=duration+16668),f'切点越界 {row}, 源长 {duration/1e6}')
        check(kind!='photo' or off==0,'静态图入点应为零')
        vol=float(row.get('volume',1))
        check(math.isfinite(vol) and vol>=0,'音量不合法')
        if path not in assets:
            assets[path]=media(path,stage/'Resources/local'/f'{len(assets)+1:03}')
        token=uid()
        key='audios' if kind=='audio' else 'videos'
        item=dict(T[key],id=token,duration=duration,path=str(assets[path]))
        if kind=='audio':
            item.update(local_material_id=token,music_id=token,name=path.name)
        else:
            item.update(material_id=token,material_name=path.name,type=kind,width=w,height=h,has_audio=audio)
        put(sub,key,item)
        speed=put(sub,'speeds',dict(T['speeds'],id=uid(),speed=rate))
        s=deepcopy(T[tracks[slot]['type']])
        s.update(id=uid(),material_id=token,target_timerange=timer(a,b),
                 source_timerange=timer(off,off+span),speed=rate,render_index=slot,
                 volume=vol,last_nonzero_volume=vol or 1.0,extra_material_refs=[speed])
        if kind=='video':
            scale=max(w/h/.75,.75*h/w)
            s['clip']['scale']=dict(x=scale,y=scale)
            s['clip']['transform'].update(x=row.get('x',0.),y=row.get('y',0.))
        if kind=='audio':check(rate==1,'人声仅原速')
        tracks[slot]['segments'].append(s)
    width=max((glyphs(r['text']) for r in plan['subs']),default=0)
    size=round(min(6.8,110/max(width,1)),2)
    check(size>=5.0,'字幕过长，请按口播切成短句')
    for row in plan['subs']:
        txt=row['text']
        check(txt.strip() and len(txt.splitlines())==1 and '\n' not in txt and '\r' not in txt,'字幕不可换行')
        m=deepcopy(T['texts']);c=m['content'];c['text']=txt
        c['styles'][0].update(size=row.get('font_size',9.45),bold=True,range=[0,len(txt.encode('utf-16-le'))//2])
        c['styles'][0]['strokes'][0]['width']=.045
        m.update(id=uid(),content=encode(c),line_max_width=1.0,line_feed=0)
        s=deepcopy(T['text']);s['clip']['transform']=dict(x=0.,y=round(1-2*row['y'],4))
        s.update(id=uid(),material_id=put(sub,'texts',m),target_timerange=timer(on_grid(row['start'])-origin,on_grid(row['end'])-origin),render_index=2)
        tracks[2]['segments'].append(s)
    print('字幕最大等效字数',round(width,1),'统一字号',size)
    folder=stage/'subdraft'/sub['id']
    cfg=dict(T['subconfig'],id=sub['id'],project_id=sub['id'],name=sub['name'],rough_cut_duration=length,
             create_time=ts//1000000,import_time_ms=ts//1000,cover_width=240,cover_height=320)
    write(folder/'sub_draft_config.json',cfg)
    cover=next((r for r in rows[1:] if on_grid(r['start'])==origin and probe(P(r['path']))[0]=='video'),rows[0])
    sp.run(['ffmpeg','-v','error','-ss',str(cover.get('offset',0)),'-i',cover['path'],'-vf','scale=240:320:force_original_aspect_ratio=increase,crop=240:320','-frames:v','1','-q:v','3',str(folder/'draft_cover.jpg')],check=True)
    if not origin:shutil.copyfile(folder/'draft_cover.jpg',stage/'draft_cover.jpg')
    # 子草稿文件中保留完整包装层，内部时间线与主稿内嵌副本完全一致。
    wrap=doc('',0,ts);wrap['canvas_config'].update(width=0,height=0)
    s=deepcopy(T['outer'])
    s.update(id=uid(),material_id=uid(),target_timerange=timer(0,length),source_timerange=timer(0,length))
    refs=T['outer_materials']
    put(wrap,'videos',dict(refs['videos'],id=s['material_id'],width=CANVAS['width'],height=CANVAS['height'],
                           duration=length,material_name=sub['name'],has_audio=True))
    for k in ['drafts','speeds','placeholder_infos','canvases','sound_channel_mappings','material_colors','vocal_separations']:
        m=dict(refs[k],id=uid())
        if k=='drafts':
            m.update(draft=sub,combination_id=uid(),draft_config_path=str(folder/'sub_draft_config.json'),
                     draft_file_path=str(folder/'draft_content.json'),draft_cover_path=str(folder/'draft_cover.jpg'))
        s['extra_material_refs'].append(put(wrap,k,m))

    tr=track('video','');tr['segments'].append(s);wrap['tracks']=[tr]
    write(folder/'draft_content.json',wrap)
    seg=deepcopy(s);seg['target_timerange']=timer(origin,origin+length)
    main['tracks'][0]['segments'].append(seg)
    for k,values in wrap['materials'].items(): main['materials'][k].extend(values)

def parts(plan):
    for c in plan['chapters']:
        a,b=on_grid(c['start']),on_grid(c['end'])
        yield c['name'],a,b,dict(photo=plan['photo'],duration=(b-a)/1e6,**{k:[r for r in plan[k] if a<=on_grid(r['start'])<b] for k in ('clips','subs')})
def assemble(plan,stage):
    ts=time.time_ns()//1000
    length=on_grid(plan['duration'])
    main=doc('成片',length,ts)
    main['config']['combination_max_index']=len(plan['chapters'])+1
    main['tracks']=[track('video','按章节编辑')]
    assets={}
    for name,a,b,p in parts(plan):
        chapter(p,name,ts,a,b-a,stage,assets,main)
    key=main['id'];project=uid()
    proj=deepcopy(T['project']);proj.update(id=project,main_timeline_id=key,create_time=ts,update_time=ts)
    proj['timelines'][0].update(id=key,create_time=ts,update_time=ts)
    layout=deepcopy(T['layout']);layout['activeTimeline']=key;layout['dockItems'][0]['timelineIds']=[key]
    meta=dict(T['meta'],draft_name=TITLE,draft_id=project,draft_root_path=str(stage.parent),draft_fold_path=str(stage),
              tm_draft_create=ts,tm_draft_modified=ts,tm_duration=length,draft_timeline_materials_size_=sum(f.stat().st_size for f in assets.values()))
    write(stage/'draft_meta_info.json',meta);write(stage/'Timelines/project.json',proj);write(stage/'timeline_layout.json',layout)
    for p in ['draft_info.json','draft_content.json',f'Timelines/{key}/draft_info.json']:write(stage/p,main)


def verify(stage,plan):
    m=load(stage/'draft_meta_info.json')
    main=load(stage/'draft_info.json');key=main['id'];length=on_grid(plan['duration'])
    assert main==load(stage/'draft_content.json')==load(stage/f'Timelines/{key}/draft_info.json')
    assert load(stage/'timeline_layout.json')['activeTimeline']==key==load(stage/'Timelines/project.json')['main_timeline_id']
    assert m['tm_duration']==main['duration']==length and m['draft_fold_path']==str(stage) and m['draft_name']==TITLE
    assert main['fps']==60 and main['canvas_config']==CANVAS
    outer=main['tracks'][0]['segments'];prev=0
    count=0
    for seg,c,(name,a,b,p) in zip(outer,main['materials']['drafts'],parts(plan),strict=True):
        assert prev==a and seg['target_timerange']==timer(a,b) and seg['source_timerange']==timer(0,b-a)
        assert c['id'] in seg['extra_material_refs']
        prev=b
        sub=c['draft']
        assert sub['duration']==b-a and sub['name']==name and sub['fps']==60 and sub['canvas_config']==CANVAS
        assert load(c['draft_file_path'])['materials']['drafts'][0]==c and load(c['draft_config_path'])['id']==sub['id']
        items={v['id']:v for group in sub['materials'].values() for v in group}
        assert len(items)==sum(map(len,sub['materials'].values()))
        groups=[[dict(path=plan['photo'],start=a/1e6,duration=(b-a)/1e6,volume=0)],[],p['subs'],[]]
        for r in sorted(p['clips'],key=lambda r:r['start']):groups[3 if probe(P(r['path']))[0]=='audio' else 1].append(r)
        for i,(tr,rows) in enumerate(zip(sub['tracks'],groups,strict=True)):
            last=0
            for s,r in zip(tr['segments'],rows,strict=True):
                v=items[s['material_id']]
                j=on_grid(r['start'])-a;k=on_grid(r['end'] if i==2 else r['start']+r['duration'])-a
                assert s['target_timerange']==timer(j,k) and last<=j<k<=b-a,(name,i,last,j,k,b-a)
                last=k
                if i==2:
                    assert json.loads(v['content'])['text']==r['text'] and abs(s['clip']['transform']['y']-(1-2*r['y']))<.0001
                else:
                    source=P(r['path']);dst=P(v['path']);sr=s['source_timerange']
                    assert stage/'Resources/local' in dst.parents and dst.name==source.name and dst.stat().st_size==source.stat().st_size
                    assert sr['start']==us(r.get('offset',0)) and sr['start']+sr['duration']<=v['duration'] and 0<sr['duration']
                    assert abs(sr['duration']/s['speed']-(k-j))<=16668 and s['volume']==r.get('volume',1)
                    if i==3:assert s['speed']==1
                    else:assert s['clip']['scale']['x']==s['clip']['scale']['y']
                    if i:count+=1
        print(name,round((b-a)/1e6,3),[len(x) for x in groups])
    assert prev==length and count==len(plan['clips'])
    return m

def build(folder,plan):
    folder.mkdir(parents=True,exist_ok=False)
    assemble(plan,folder)
    verify(folder,plan)

def install(stage,plan,root=ROOT):
    m=verify(stage,plan)
    index=root/'root_meta_info.json'
    old=index.read_bytes()
    info=json.loads(old);rows=info['all_draft_store']
    target=root/TITLE
    check(not target.exists() and all(r['draft_name']!=TITLE and r['draft_id']!=m['draft_id'] for r in rows),'同名或同编号草稿已存在')
    ts=time.time_ns()//1000
    tmp=root/f'.kling-{ts}.tmp'
    shutil.copytree(stage,tmp,copy_function=lambda s,t:media(P(s),P(t).parent))
    for p in tmp.rglob('*.json'):
        p.write_text(p.read_text().replace(str(stage),str(target)))
    m.update(draft_fold_path=str(target),draft_root_path=str(root),tm_draft_create=ts,tm_draft_modified=ts)
    (tmp/'draft_meta_info.json').write_text(encode(m))
    row={k:type(v)() for k,v in rows[0].items()} if rows else {}
    row.update(draft_name=TITLE,draft_id=m['draft_id'],draft_root_path=str(root),draft_fold_path=str(target),
               draft_cover=str(target/'draft_cover.jpg'),draft_json_file=str(target/'draft_info.json'),
               draft_new_version=m['draft_new_version'],tm_duration=m['tm_duration'],tm_draft_create=ts,tm_draft_modified=ts,
               streaming_edit_draft_ready=True,draft_timeline_materials_size=m['draft_timeline_materials_size_'])
    rows.insert(0,row)
    check(not target.exists() and index.read_bytes()==old,'剪映草稿列表已变更')
    tmp.rename(target)
    verify(target,plan)
    (stage.parent/f'index-before-{ts}.json').write_bytes(old)
    new=root/f'.kling-index-{ts}.tmp'
    write(new,info)
    os.chmod(new,index.stat().st_mode&0o777)
    check(index.read_bytes()==old and not (target/'.locked').exists(),'剪映已变动，未写入索引')
    new.replace(index)
    check(load(index)==info and rows[1:]==json.loads(old)['all_draft_store'],'工程列表状态异常')
    print('已新增',target,'其余工程列表不变')
    return target

if __name__=='__main__':
    plan=load(BASE.parent/'timeline.json')
    stage=BASE/'stage'/TITLE
    if sys.argv[1:]==['--install']:install(stage,plan)
    elif sys.argv[1:]==['--verify']:verify(stage,plan)
    elif len(sys.argv)==1:build(stage,plan)
    else:raise SystemExit('参数不正确')
