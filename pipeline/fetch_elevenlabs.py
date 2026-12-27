"""Download finished ElevenLabs lines listed in this session log, convert to work/voice/pNNN.wav, write settings.json.
Usage (repo root): python3 pipeline/fetch_elevenlabs.py EP [flow_id]   (existing WAVs are kept; delete one to refetch)"""
import re,glob,json,os,sys,subprocess,urllib.request
ep=sys.argv[1]
sc=json.load(open(ep+'/script.json'))['paragraphs']; want={p['tts_text']:p['id'] for p in sc}
gens={}
def walk(o):
    if isinstance(o,dict):
        if o.get('generation_links') and o.get('generations'):
            t={g['id']:g for g in o['generations']}
            for l in o['generation_links']:
                g=t.get(l['generation_id'])
                if g: gens[g['prompt']]=(g['id'],l['fallback_download_url'],g['duration_secs'],g['price']['credits'])
        for v in o.values(): walk(v)
    elif isinstance(o,list):
        for v in o: walk(v)
    elif isinstance(o,str) and 'fallback_download_url' in o:
        try: walk(json.loads(o))
        except Exception: pass
for f in glob.glob('/root/.claude/projects/**/*.jsonl',recursive=True):
    for line in open(f):
        if 'fallback_download_url' in line:
            try: walk(json.loads(line))
            except Exception: pass
s={"engine":"elevenlabs","voice":"Adam - Dominant, Firm","voice_id":"pNInz6obpgDQGcFmaJgB","model":"eleven_v4","flow_id":(sys.argv[2] if len(sys.argv)>2 else ""),"lines":{}}
for t,i in want.items():
    if t not in gens: print(i,'missing'); continue
    g,u,d,c=gens[t]; m=f'{ep}/work/voice/mp3/{i}.mp3'; w=f'{ep}/work/voice/{i}.wav'
    if not os.path.exists(w):
        subprocess.run(['curl','-sSf','-o',m,u],check=True)
        subprocess.run(['pipeline/heavy.sh','ffmpeg','-y','-v','error','-i',m,'-ac','1','-ar','24000','-c:a','pcm_s16le',w],check=True)
    s['lines'][i]={"generation_id":g,"duration":d,"credits":c}; print(i,g,d,c,os.path.getsize(w))
json.dump(s,open(ep+'/work/voice/settings.json','w'),indent=1)
