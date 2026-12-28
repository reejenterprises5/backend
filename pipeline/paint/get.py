# python3 pipeline/paint/get.py <episode dir> <slug> -> wait for the Kaggle job, download to <episode>/work/images/
import sys,time,os,requests
B='https://www.kaggle.com/api/v1/';ep,s=sys.argv[1:3];q=dict(userName='lordshadow12',kernelSlug=s)
d=os.path.join(ep,'work/images');os.makedirs(d,exist_ok=True)
def out(tok=None):
    while True:
        r=requests.get(B+'kernels/output',params={**q,**({'pageToken':tok} if tok else {})})
        if r.ok:return r.json()
        time.sleep(int(r.headers.get('Retry-After',60))+5)
while True:
    o=out()
    if o.get('log'):break
    time.sleep(75)
open(d+'/'+s+'.log','w').write(o['log'])
while True:
    for f in o.get('files',[]):
        if f['fileName'].endswith('.png'):open(d+'/'+os.path.basename(f['fileName']),'wb').write(requests.get(f['url']).content)
    if not o.get('nextPageToken'):break
    o=out(o['nextPageToken'])
print(len(os.listdir(d)),'files');print(o.get('log','')[-600:])
