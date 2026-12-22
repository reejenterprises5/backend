import re,json,difflib,subprocess,pathlib
import numpy as np
from faster_whisper import WhisperModel
H=pathlib.Path(__file__).parent; m=WhisperModel('small',device='cpu',compute_type='int8')
parts=(H.parent/'script.md').read_text().split('\n## ')[1:]; n=lambda s:re.sub(r"[^a-z0-9' ]",' ',s.lower()).split()
out=json.loads((H/'words.json').read_text()) if (H/'words.json').exists() else {}
for i,p in enumerate(parts,1):
    f=H/f'raw/part{i}.mp3'
    if not f.exists(): print(i,'missing'); continue
    s,_=m.transcribe(np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',str(f),'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True,check=True).stdout,np.float32),language='en',word_timestamps=True,beam_size=5)
    w=[(x.word.strip(),round(x.start,2),round(x.end,2)) for g in s for x in g.words]; out[i]=w
    a=n(' '.join(re.findall(r'^\d+\. (.*)',p,re.M))); b=n(' '.join(x[0] for x in w))
    print(i,[(a[o[1]:o[2]],b[o[3]:o[4]]) for o in difflib.SequenceMatcher(None,a,b,False).get_opcodes() if o[0]!='equal'])
(H/'words.json').write_text(json.dumps(out))
