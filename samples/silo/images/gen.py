# Runs on Kaggle (free GPU). Makes the painted shots with Z-Image-Turbo (Apache-2.0).
import subprocess,sys,time,json,os
subprocess.run([sys.executable,'-m','pip','install','-q','-U','diffusers','transformers','accelerate','safetensors'],check=True)
import torch
from diffusers import ZImagePipeline
print(torch.__version__,torch.cuda.device_count(),torch.cuda.get_device_name(0),flush=True)
JOBS=json.loads(r'''__JOBS__''')
p=ZImagePipeline.from_pretrained('Tongyi-MAI/Z-Image-Turbo',torch_dtype=torch.bfloat16); p.enable_model_cpu_offload()
try:p.vae.enable_tiling()
except Exception as e:print(e)
t0=time.time()
for j in JOBS:
    for s in j['seeds']:
        t=time.time();im=p(prompt=j['prompt'],height=720,width=1280,num_inference_steps=9,guidance_scale=0.0,generator=torch.Generator('cpu').manual_seed(s)).images[0]
        im.save(f"{j['id']}_{s}.png");print(j['id'],s,round(time.time()-t,1),flush=True)
# depth maps (Depth-Anything-V2-Small, Apache-2.0) so stills can move in 3D
del p
import gc,glob;gc.collect();torch.cuda.empty_cache()
from transformers import pipeline
from PIL import Image
d=pipeline('depth-estimation',model='depth-anything/Depth-Anything-V2-Small-hf',device=0)
for f in sorted(glob.glob('*.png')):
    d(Image.open(f).convert('RGB'))['depth'].convert('L').resize((1280,720)).save(f[:-4]+'_depth.png')
print('done',flush=True)
