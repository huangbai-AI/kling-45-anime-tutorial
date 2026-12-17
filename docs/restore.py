"""只创建新的本地草稿副本，默认输出到当前资料夹。"""
from pathlib import Path
import json,hashlib,os,shutil,sys,time,uuid
base=Path(__file__).resolve().parent
def check(ok,why):
 if not ok:raise SystemExit(why)
def encode(d):return json.dumps(d,ensure_ascii=False,separators=(',',':'))
def read(f):return json.loads(f.read_text(encoding='utf-8'))
def hashfile(f):
 h=hashlib.sha256()
 with f.open('rb') as fp:
  for b in iter(lambda:fp.read(1048576),b''):h.update(b)
 return h.hexdigest()
def restore(root,register=False):
 root=root.resolve(); name='可灵4.5动漫教程-分章修订-恢复'
 src=base/'工程';dst=root/name
 for k,h in read(base/'SHA256.json').items():
  f=src/k
  check(f.is_file() and hashfile(f)==h,'文件缺失或受损 '+k)
 check(not dst.exists(),'已存在同名目录，未覆盖。')
 if register:
  index=root/'root_meta_info.json'
  check(index.is_file(),'未识别剪映草稿目录。请先打开一次剪映再退出。')
  old=index.read_bytes();data=json.loads(old);rows=data['all_draft_store']
  check(not any(r.get('draft_name')==name for r in rows),'已有同名草稿，未覆盖。')
 ids=read(src/'draft_meta_info.json')['draft_id'];newid=str(uuid.uuid4()).upper()
 root.mkdir(parents=True,exist_ok=True)
 shutil.copytree(src,dst)
 for f in dst.rglob('*.json'):
  z=f.read_text(encoding='utf8').replace('@@PROJECT@@',encode(str(dst))[1:-1]).replace('@@ROOT@@',encode(str(root))[1:-1]).replace(ids,newid)
  json.loads(z);f.write_text(z,encoding='utf8')
 meta=dst/'draft_meta_info.json';m=read(meta);now=time.time_ns()//1000
 m.update(draft_name=name,tm_draft_create=now,tm_draft_modified=now)
 meta.write_text(encode(m),encoding='utf8')
 main=read(dst/'draft_info.json')
 check(len(main['tracks'][0]['segments'])==5 and main['duration']==100700000,'时间线异常')
 check(main==read(dst/'Timelines'/main['id']/'draft_info.json')==read(dst/'draft_content.json'),'时间线副本有差异')
 for ch in main['materials']['drafts']:
  check(read(Path(ch['draft_file_path']))['materials']['drafts'][0]['draft']==ch['draft'],'章节异常')
  for key in ['videos','audios']:
   for mat in ch['draft']['materials'][key]:
    f=Path(mat['path'])
    check(dst in f.parents and f.is_file(),'素材路径错误 '+str(f))
 if register:
  row={k:type(v)() for k,v in rows[0].items()} if rows else {}
  for k in ['draft_name','draft_id','draft_root_path','draft_fold_path','draft_new_version','tm_draft_create','tm_duration']: row[k]=m[k]
  row.update(draft_cover=str(dst/'draft_cover.jpg'),draft_json_file=str(dst/'draft_info.json'),tm_draft_modified=now,streaming_edit_draft_ready=True,draft_timeline_materials_size=m['draft_timeline_materials_size_'])
  rows.insert(0,row)
  backup=base/('剪映目录备份-'+str(now)+'.json')
  backup.write_bytes(old)
  tmp=root/('.restore-'+str(now)+'.tmp')
  tmp.write_text(encode(data),encoding='utf8')
  check(index.read_bytes()==old,'剪映目录已变动，已停止登记。')
  os.chmod(tmp,index.stat().st_mode&0o777);tmp.replace(index)
 print('已校验并还原',dst)
if __name__=='__main__':
 if sys.argv[1:]==['--install']:
  import subprocess
  check(sys.platform=='darwin','自动登记仅适用于 Mac。')
  check(subprocess.run(['pgrep','-x','VideoFusion-macOS'],stdout=subprocess.DEVNULL).returncode==1,'请先完全退出剪映。')
  restore(Path.home()/'Movies/JianyingPro/User Data/Projects/com.lveditor.draft',True)
 elif len(sys.argv)==1:restore(base)
 else:raise SystemExit('python3 restore.py [--install]')
