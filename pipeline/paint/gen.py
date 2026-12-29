# Runs on Kaggle (free GPU). Makes the painted shots with Z-Image-Turbo (Apache-2.0).
import subprocess,sys,time,json,os
subprocess.run([sys.executable,'-m','pip','install','-q','-U','diffusers','transformers','accelerate','safetensors'],check=True)
import torch
from diffusers import ZImagePipeline
print(torch.__version__,torch.cuda.device_count(),torch.cuda.is_available() and torch.cuda.get_device_name(0),flush=True)
JOBS=json.loads(r'''__JOBS__''')
M=os.environ.get('MODEL','Tongyi-MAI/Z-Image-Turbo');W,H=int(os.environ.get('W',1280)),int(os.environ.get('H',720));DT=torch.bfloat16
import gc,traceback
from diffusers import ZImageTransformer2DModel
def clean():gc.collect();torch.cuda.empty_cache()
# 1) encode all prompts, then throw the text encoder away
dev='cuda:0' if torch.cuda.is_available() else 'cpu'
p=ZImagePipeline.from_pretrained(M,transformer=None,vae=None,torch_dtype=DT).to(dev);E={}
with torch.no_grad():
    for j in JOBS:E[j['id']]=[x.cpu() for x in p.encode_prompt(prompt=j['prompt'],device=dev,do_classifier_free_guidance=False)[0]]
del p;clean();print('prompts encoded',flush=True)
# 2) painter: try the fastest memory plan first, fall back when it does not fit
def load(plan):
    if plan=='split':
        assert torch.cuda.device_count()>1,'one GPU only'
        t=ZImageTransformer2DModel.from_pretrained(M,subfolder='transformer',torch_dtype=DT,device_map='auto',max_memory={0:'7GiB',1:'9GiB'})
        print('layers on',set(map(str,t.hf_device_map.values())),flush=True)
    else:t=ZImageTransformer2DModel.from_pretrained(M,subfolder='transformer',torch_dtype=DT)
    p=ZImagePipeline.from_pretrained(M,transformer=t,text_encoder=None,tokenizer=None,torch_dtype=DT)
    if plan=='group':t.enable_group_offload(onload_device=torch.device(dev),offload_device=torch.device('cpu'),offload_type='block_level',num_blocks_per_group=4)
    if plan=='sequential':p.enable_sequential_cpu_offload()
    else:p.vae.to(dev)
    p.vae.enable_tiling();return p
# float16 is ~7x faster than bfloat16 on a T4 but its range is tiny. Every overflow-prone product here is followed by an
# RMSNorm that divides any constant back out, so shrink the inputs first and keep the running sum in float32.
def half_safe(t):
    from diffusers.models.transformers.transformer_z_image import ZImageTransformerBlock
    pre=lambda m,f:m.register_forward_pre_hook(f)
    for m in t.modules():
        if isinstance(m,ZImageTransformerBlock):
            pre(m,lambda m,a:(a[0].float(),)+tuple(a[1:]))
            pre(m.feed_forward.w3,lambda m,a:(a[0]/64,))
            pre(m.attention.to_v,lambda m,a:(a[0]/16,))
            m.feed_forward.w1.register_forward_hook(lambda m,a,o:o.clamp(-6e4,6e4))
    for f in t.all_final_layer.values():pre(f.linear,lambda m,a:(a[0].to(m.weight.dtype),))
def emb(x):return (x.to(dev).float()/64).to(DT) if DT==torch.float16 else x.to(dev,DT)   # RMSNorm comes first here too
def paint(p,j,s):
    return p(prompt=None,prompt_embeds=[emb(x) for x in E[j['id']]],height=H,width=W,num_inference_steps=9,guidance_scale=0.0,generator=torch.Generator('cpu').manual_seed(s)).images[0]
def ok(im):
    import numpy as np;a=np.asarray(im).astype(float);return a.std()>12 and np.abs(a[1:]-a[:-1]).mean()<45
p=None;t=time.time()
if torch.cuda.is_available():
    try:
        DT=torch.float16;p=load('split');half_safe(p.transformer);p.vae.to(torch.float32);t=time.time();im=paint(p,JOBS[0],JOBS[0]['seeds'][0]);im.save('_fp16test.png');g=ok(im);print('float16',round(time.time()-t,1),'s good' if g else 's BAD picture',flush=True)
        if not g:p=None
    except Exception:traceback.print_exc();p=None
    if p is None:DT=torch.bfloat16
    clean()
for plan in [] if p else os.environ.get('PLANS','split,group,sequential').split(','):
    try:p=load(plan);paint(p,JOBS[0],JOBS[0]['seeds'][0]);print('PLAN',plan,flush=True);break
    except Exception:traceback.print_exc();p=None
    clean()
assert p is not None,'no memory plan worked'
for s in JOBS[0]['seeds']:          # every shot once first, then the second takes
    for j in JOBS:
        t=time.time()
        try:paint(p,j,s).save(f"{j['id']}_{s}.png");print(j['id'],s,round(time.time()-t,1),flush=True)
        except Exception:traceback.print_exc();clean()
# depth maps (Depth-Anything-V2-Small, Apache-2.0) so stills can move in 3D
del p;clean()
import glob
from transformers import pipeline
from PIL import Image
d=pipeline('depth-estimation',model='depth-anything/Depth-Anything-V2-Small-hf',device=dev)
for f in sorted([x for x in glob.glob('*.png') if x[0]!='_']):
    d(Image.open(f).convert('RGB'))['depth'].convert('L').resize((W,H)).save(f[:-4]+'_depth.png')
print('done',flush=True)
