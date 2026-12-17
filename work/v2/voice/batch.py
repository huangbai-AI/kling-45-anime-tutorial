from concurrent.futures import ThreadPoolExecutor
import subprocess as sb,time,sys
def do(arg):
 j,n=arg
 time.sleep((j%5)*1.5)
 r=sb.run(['bash','gen.sh',n],stdin=sb.DEVNULL,stdout=open(n+'.log','w'),stderr=sb.STDOUT)
 print(n,r.returncode,flush=True)
 if not r.returncode: sb.run(['.env/bin/python','analyze.py',n+'/raw.wav'],stdout=open(n+'/analysis.txt','w'))
with ThreadPoolExecutor(max_workers=5) as pool:
 list(pool.map(do,enumerate(sys.argv[1:])))
