from concurrent.futures import ThreadPoolExecutor
import subprocess as sb,time,sys
def do(n):
 i=int(n)
 time.sleep(((i-2)%4)*2.45)
 r=sb.run(['bash','gen.sh',str(i)],stdin=sb.DEVNULL)
 if not r.returncode: sb.run(['alignenv/bin/python','analyze.py',str(i)+'/raw.wav'],stdout=open(str(i)+'/analysis.txt','w'))
with ThreadPoolExecutor(max_workers=4) as pool:
 list(pool.map(do,sys.argv[1:]))
