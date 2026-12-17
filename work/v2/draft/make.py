from pathlib import Path
src=Path('work/draft/build.py').read_text()
pre=src[:src.index('def assemble')].replace("TITLE='可灵4.5动漫教程-黄白'","TITLE='可灵4.5动漫教程-分章修订'").replace("check(not v or abs(w/h-.75)<.003", "check(not v or w*h>0")
part=src[src.index("    sub=doc("):src.index("    main=doc(")]
part=part.replace("sub=doc('可灵4.5动漫教程',length,ts)","sub=doc(name,length,ts)").replace("    assets={}","").replace("on_grid(row['start'])","on_grid(row['start'])-origin").replace("on_grid(row['end'])","on_grid(row['end'])-origin").replace("on_grid(row['start']+row['duration'])","on_grid(row['start']+row['duration'])-origin").replace("start=0,duration=plan['duration']","start=origin/1e6,duration=length/1e6")
part=part.replace("check(0<=a<b<=length and off>=0 and off+b-a<=duration+16668", """span=min(us(row['take']) if 'take' in row else b-a,duration-off)
        rate=span/(b-a) if 'take' in row else 1.
        check(0.5<=rate<=1.8 and 0<=a<b<=length and off>=0 and span>0 and ('take' in row or off+b-a<=duration+16668)""").replace("speed=1.0","speed=rate").replace("source_timerange=timer(off,min(off+b-a,duration))","source_timerange=timer(off,off+span),speed=rate").replace("        tracks[slot]['segments'].append(s)", """        if kind=='video':
            scale=max(w/h/.75,.75*h/w)
            s['clip']['scale']=dict(x=scale,y=scale)
            s['clip']['transform'].update(x=row.get('x',0.),y=row.get('y',0.))
        if kind=='audio':check(rate==1,'人声仅原速')
        tracks[slot]['segments'].append(s)""")
part=part.replace("size=size,bold","size=row.get('font_size',9.45),bold").replace("        m.update(id=", """        c['styles'][0]['strokes'][0]['width']=.045
        m.update(id=""").replace("y=-.64","y=round(1-2*row['y'],4)")
part+=src[src.index("    folder=stage/"):src.index("    for d,label")]
part=part.replace("on_grid(r['start'])==0","on_grid(r['start'])==origin").replace("'scale=240:320'","'scale=240:320:force_original_aspect_ratio=increase,crop=240:320'").replace("str(stage/'draft_cover.jpg')","str(folder/'draft_cover.jpg')").replace("shutil.copyfile(stage/'draft_cover.jpg',folder/'draft_cover.jpg')","if not origin:shutil.copyfile(folder/'draft_cover.jpg',stage/'draft_cover.jpg')")
tail=src[src.index("    key=main['id'];project"):src.index("def verify(")]
end=src[src.index("def build(folder"):]
out=pre+"""
def chapter(plan,name,ts,origin,length,stage,assets,main):
"""+part+"""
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
"""+tail+"""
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

"""+end
Path('work/v2/draft/build.py').write_text(out)
