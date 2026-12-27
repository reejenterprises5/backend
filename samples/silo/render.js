// node render.js sheet            -> work/sheet-*.jpg   (check frames)
// node render.js video <n> <of>   -> work/part<n>.mp4  (one slice of the film)
const {chromium}=require('playwright'),fs=require('fs'),{spawn}=require('child_process');
const FPS=24,T=JSON.parse(fs.readFileSync('timing.json')),b64=f=>fs.readFileSync(f).toString('base64');
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1920,height:1080}});p.on('pageerror',e=>{console.error('PAGE',e.message);process.exit(1)});
 await p.setContent(`<style>@font-face{font-family:Head;src:url(data:font/woff2;base64,${b64('fonts/anton-latin-400-normal.woff2')})}@font-face{font-family:Hand;src:url(data:font/woff2;base64,${b64('fonts/patrick-hand-latin-400-normal.woff2')})}</style>`);
 const js=fs.readFileSync('art.js','utf8')+fs.readFileSync('scenes.js','utf8')+`
 window.T=${JSON.stringify(T)};
 Wd=(id,re,n=1)=>{const s=T.segs.find(x=>x.id==id),m=s.words.filter(w=>re.test(w[0]));if(!m.length)throw Error('no word '+id+re);return m[Math.min(n,m.length)-1][1]};
 const cv=document.createElement('canvas'),cx=document.createElement('canvas');cv.width=cx.width=1920;cv.height=cx.height=1080;const A=cv.getContext('2d'),B=cx.getContext('2d');
 const one=(ctx,s,t)=>{c=ctx;c.setTransform(1,0,0,1,0,0);c.globalAlpha=1;c.globalCompositeOperation='source-over';c.fillStyle='#000';c.fillRect(0,0,1920,1080);S[s.id](t,s.len)};
 window.frame=t=>{let i=T.segs.findIndex(s=>t<s.start+s.len);if(i<0)i=T.segs.length-1;const s=T.segs[i],st=i?s.start:0,u=Math.max(0,t-s.start);one(A,s,u);
  if(i&&u<.35&&t>=s.start){const q=T.segs[i-1];one(B,q,q.len+u-.001);A.setTransform(1,0,0,1,0,0);A.globalAlpha=1-u/.35;A.drawImage(cx,0,0);A.globalAlpha=1}
  if(t<.6){A.fillStyle='rgba(0,0,0,'+(1-t/.6)+')';A.fillRect(0,0,1920,1080)}
  return cv.toDataURL('image/jpeg',.94)};`;
 await p.evaluate(async js=>{await document.fonts.load('40px Head');await document.fonts.load('40px Hand');(0,eval)(js+';init()')},js);
 const get=async t=>Buffer.from((await p.evaluate(t=>frame(t),t)).split(',')[1],'base64');
 const [,,mode,n,of]=process.argv;
 if(mode=='sheet'){let k=0,t0=Date.now();for(const s of T.segs)for(const f of (n?n.split(',').map(Number):[.15,.5,.85])){fs.writeFileSync(`work/c${String(k++).padStart(3,'0')}.jpg`,await get(s.start+s.len*f))}console.log(k,'frames',(Date.now()-t0)/k,'ms each')}
 else if(mode=='at'){for(const t of n.split(','))fs.writeFileSync(`work/at${t}.jpg`,await get(+t))}
 else{const N=Math.round(T.total*FPS),a=Math.floor(N*n/of),z=Math.floor(N*(+n+1)/of),ff=spawn('ffmpeg',['-y','-loglevel','error','-f','image2pipe','-c:v','mjpeg','-r',FPS,'-i','-','-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-r',FPS,`work/part${n}.mp4`],{stdio:['pipe','inherit','inherit']});
  for(let i=a;i<z;i++)if(!ff.stdin.write(await get(i/FPS)))await new Promise(r=>ff.stdin.once('drain',r));ff.stdin.end();await new Promise(r=>ff.on('close',r))}
 await b.close()})();
