# python3 run.py <slug> <seeds> id,id  -> push private Kaggle GPU job
import sys,json,os,subprocess
from shots import *
slug,seeds,ids=sys.argv[1],[int(x) for x in sys.argv[2].split(',')],sys.argv[3].split(',')
J=[dict(id=i,prompt=STYLE+SHOTS[i],seeds=seeds) for i in ids]
import requests
B='https://www.kaggle.com/api/v1/'
src=open('gen.py').read().replace('__JOBS__',json.dumps(J))
r=requests.post(B+'kernels/push',json=dict(slug='lordshadow12/'+slug,newTitle=slug,text=src,language='python',kernelType='script',isPrivate=True,enableGpu=True,enableInternet=True,machineShape='NvidiaTeslaT4',datasetDataSources=[],competitionDataSources=[],kernelDataSources=[],modelDataSources=[],categoryIds=[]))
print(r.status_code,r.text[:600])
