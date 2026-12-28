# python3 pipeline/paint/run.py <episode dir> <slug> <seeds> <id,id | prefix*> -> private Kaggle GPU job (free)
# Prompts come from <episode>/images/shots.py: STYLE + SHOTS[id]
import sys,json,os,requests
ep,slug,seeds,ids=sys.argv[1:5];sys.dont_write_bytecode=True;sys.path.insert(0,ep+'/images');from shots import STYLE,SHOTS
ids=[k for k in SHOTS if any(k==i or i[-1]=='*' and k.startswith(i[:-1]) for i in ids.split(','))]
J=[dict(id=i,prompt=STYLE+SHOTS[i],seeds=[int(x) for x in seeds.split(',')]) for i in ids]
src=open(os.path.dirname(os.path.abspath(__file__))+'/gen.py').read().replace('__JOBS__',json.dumps(J));compile(src,'gen','exec')
r=requests.post('https://www.kaggle.com/api/v1/kernels/push',json=dict(slug='lordshadow12/'+slug,newTitle=slug,text=src,language='python',kernelType='script',isPrivate=True,enableGpu=True,enableInternet=True,machineShape='NvidiaTeslaT4',datasetDataSources=[],competitionDataSources=[],kernelDataSources=[],modelDataSources=[],categoryIds=[]))
print(len(ids),'shots',r.status_code,r.text[:200])
