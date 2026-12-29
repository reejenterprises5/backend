# python3 pipeline/paint/get.py <episode dir> <slug> [slug ...] -> wait for Kaggle jobs, download to <episode>/work/images/
# Polls the light "status" call every 3 min and asks for "output" only once a job has ended:
# polling "output" itself used up Kaggle's request allowance (HTTP 429) and hid finished jobs.
import sys,time,os,requests
B='https://www.kaggle.com/api/v1/kernels/';ep=sys.argv[1]
d=os.path.join(ep,'work/images');os.makedirs(d,exist_ok=True)
say=lambda *a:print(time.strftime('%H:%M'),*a,flush=True)
def get(path,**q):
    wait=60
    while True:
        r=requests.get(B+path,params=q,timeout=120)
        if r.ok:return r.json()
        if r.status_code not in(429,500,502,503,504):sys.exit(f'{path}: HTTP {r.status_code} {r.text[:200]}')
        ra=r.headers.get('Retry-After','');wait=max(wait,int(ra) if ra.isdigit() else 0)
        say(path,'HTTP',r.status_code,'- retry in',wait,'s');time.sleep(wait);wait=min(wait*2,900)
bad=0
for s in sys.argv[2:]:
    q=dict(userName='lordshadow12',kernelSlug=s);last=None
    while True:
        st=get('status',**q);x=st.get('status')
        if x!=last:say(s,x,st.get('failureMessage') or '');last=x
        if x not in('queued','running'):break
        time.sleep(180)
    tok=None;n=0
    while True:
        o=get('output',**q,**({'pageToken':tok} if tok else {}))
        if o.get('log'):open(f'{d}/{s}.log','w').write(o['log'])
        for f in o.get('files',[]):
            if not f['fileName'].endswith('.png'):continue
            r=requests.get(f['url'],timeout=300);r.raise_for_status()
            open(os.path.join(d,os.path.basename(f['fileName'])),'wb').write(r.content);n+=1
        tok=o.get('nextPageToken')
        if not tok:break
        time.sleep(5)
    say(s,n,'pictures downloaded');bad|=n==0 or x!='complete'
sys.exit(int(bad))
