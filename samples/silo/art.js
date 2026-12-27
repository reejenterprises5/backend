// Survival-story sample: all artwork drawn in code. World units: 100 = 1 foot, ground y=0, up is negative.
const W=1920,H=1080,INK='#15161b';let c;
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),lerp=(a,b,t)=>a+(b-a)*t,ez=t=>{t=cl(t);return t*t*(3-2*t)},ramp=(t,a,d=.5)=>ez((t-a)/d);
const pop=(t,a)=>{let x=cl((t-a)/.35);return x<=0?0:1+Math.pow(1-x,2)*Math.sin(x*9)*.5-(1-x)*(1-x)};
function rng(s){return()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const mk=(w,h,f)=>{const o=document.createElement('canvas');o.width=w;o.height=h;f(o.getContext('2d'));return o};
let wheat,wheatD,clouds,snowP=[],inkGrain;
function init(){
 const grain=(dark)=>mk(512,512,g=>{const r=rng(5);g.fillStyle=dark?'#6d4a1c':'#b97f28';g.fillRect(0,0,512,512);
  const cs=dark?['#7d5722','#5b3c15','#8a6228','#6a4719']:['#e3ae4b','#c98d30','#f0c366','#a86f20','#d79c3b'];
  for(let i=0;i<5200;i++){const x=r()*512,y=r()*512,a=r()*3.14,k=cs[r()*cs.length|0];for(const dx of[0,-512,512])for(const dy of[0,-512,512]){if(x+dx<-12||x+dx>524||y+dy<-12||y+dy>524)continue;
   g.save();g.translate(x+dx,y+dy);g.rotate(a);g.fillStyle=k;g.beginPath();g.ellipse(0,0,9,4.2,0,0,7);g.fill();g.fillStyle='rgba(60,35,5,.35)';g.fillRect(-6,-.5,12,1);g.restore()}}});
 wheat=grain(0);wheatD=grain(1);
 clouds=mk(2600,700,g=>{const r=rng(9);for(let i=0;i<150;i++){const x=r()*2600,y=r()*520,R=90+r()*190,k=r();const q=g.createRadialGradient(x,y,0,x,y,R);const col=k>.6?'92,82,88':k>.3?'44,42,54':'24,24,34';q.addColorStop(0,`rgba(${col},.42)`);q.addColorStop(1,`rgba(${col},0)`);g.fillStyle=q;g.beginPath();g.arc(x,y,R,0,7);g.fill()}});
 const r=rng(3);for(let i=0;i<260;i++)snowP.push([r()*2000,r()*1200,.5+r()*1.6,r()*6.28]);
}
const line=(p,w,col=INK)=>{c.strokeStyle=col;c.lineWidth=w;c.lineCap=c.lineJoin='round';c.beginPath();p.forEach((q,i)=>i?c.lineTo(...q):c.moveTo(...q));c.stroke()};
const rr=(x,y,w,h,r,f,s,lw=6)=>{c.beginPath();c.roundRect(x,y,w,h,r);if(f){c.fillStyle=f;c.fill()}if(s){c.strokeStyle=s;c.lineWidth=lw;c.stroke()}};
const el=(x,y,a,b,f,s,lw=6)=>{c.beginPath();c.ellipse(x,y,a,b,0,0,7);if(f){c.fillStyle=f;c.fill()}if(s){c.strokeStyle=s;c.lineWidth=lw;c.stroke()}};
const poly=(p,f,s,lw=6)=>{c.beginPath();p.forEach((q,i)=>i?c.lineTo(...q):c.moveTo(...q));c.closePath();if(f){c.fillStyle=f;c.fill()}if(s){c.strokeStyle=s;c.lineWidth=lw;c.lineJoin='round';c.stroke()}};
const glow=(x,y,R,col,a=1)=>{c.save();c.globalCompositeOperation='lighter';c.globalAlpha*=a;const g=c.createRadialGradient(x,y,0,x,y,R);g.addColorStop(0,`rgba(${col},.75)`);g.addColorStop(.35,`rgba(${col},.28)`);g.addColorStop(1,`rgba(${col},0)`);c.fillStyle=g;c.fillRect(x-R,y-R,2*R,2*R);c.restore()};
const lg=(y0,y1,...s)=>{const g=c.createLinearGradient(0,y0,0,y1);s.forEach((k,i)=>g.addColorStop(i/(s.length-1),k));return g};
const lh=(x0,x1,...s)=>{const g=c.createLinearGradient(x0,0,x1,0);s.forEach((k,i)=>g.addColorStop(i/(s.length-1),k));return g};
function text(s,x,y,size,col='#fff',k=1,al='center'){if(k<=0)return;c.save();c.translate(x,y);c.scale(k,k);c.font=`${size}px Head`;c.textAlign=al;c.textBaseline='middle';c.lineJoin='round';c.strokeStyle='#0b0b10';c.lineWidth=size*.2;c.strokeText(s,0,0);c.fillStyle=col;c.fillText(s,0,0);c.restore()}
const cam=(x,y,s,f,rot=0)=>{c.save();c.translate(W/2,H/2);c.rotate(rot);c.scale(s,s);c.translate(-x,-y);f();c.restore()};
const stamp=(s,t,a=0,col='#ffc21a')=>text(s,90,110,110,col,pop(t,a),'left');
function vig(a=.6){const g=c.createRadialGradient(W/2,H/2,420,W/2,H/2,1150);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,`rgba(4,4,12,${a})`);c.fillStyle=g;c.fillRect(0,0,W,H)}
function snow(t,a=.75,wind=60){c.fillStyle='#d9dbe4';for(const[x,y,s,p]of snowP){c.globalAlpha=a*(s/2.1);const X=((x-t*wind*s+Math.sin(t+p)*18)%2000+2000)%2000-40,Y=(y+t*70*s)%1200-60;c.beginPath();c.arc(X,Y,1.6+s*1.9,0,7);c.fill()}c.globalAlpha=1}
function sky(t,warm=1){c.fillStyle=lg(0,H*.8,'#12131d','#23222f',warm?'#5a3b35':'#30303c',warm?'#b5602c':'#454552');c.fillRect(0,0,W,H);c.globalAlpha=.95;c.drawImage(clouds,-((t*9)%600),-90);c.globalAlpha=1}
// ---------- character ----------
// o: x,y (feet) s scale, dir, hip[], feet[[],[]], hands[[],[]], look[x,y], mood, blink, shake
function man(o){const s=o.s||1,d=o.dir||1;c.save();c.translate(o.x,o.y);c.scale(s*d,s);if(o.rot)c.rotate(o.rot);
 const hip=o.hip||[0,-165],sh=o.sh||[hip[0]+4,hip[1]-128],hd=o.head||[sh[0]+4,sh[1]-82],ft=o.feet||[[-38,0],[40,0]],ha=o.hands||[[-62,-190],[66,-190]];
 const limb=(a,b,k,w)=>{const mx=(a[0]+b[0])/2,my=(a[1]+b[1])/2,dx=b[0]-a[0],dy=b[1]-a[1];c.strokeStyle=INK;c.lineWidth=w;c.lineCap='round';c.beginPath();c.moveTo(...a);c.quadraticCurveTo(mx-dy*k,my+dx*k,...b);c.stroke()};
 const coat=o.coat||'#3f6f73',coatD=o.coatD||'#2b5054';
 limb([hip[0]-14,hip[1]],ft[0],o.kn??-.12,17);limb([hip[0]+14,hip[1]],ft[1],o.kn??-.12,17);
 for(const f of ft){c.beginPath();c.roundRect(f[0]-17,f[1]-17,48,24,10);c.fillStyle='#6b3f22';c.fill();c.lineWidth=5;c.stroke()}
 limb([sh[0]-20,sh[1]+14],ha[0],o.el??.2,16);
 poly([[sh[0]-36,sh[1]-2],[sh[0]+36,sh[1]-2],[hip[0]+46,hip[1]+16],[hip[0]-46,hip[1]+16]],coat,INK,7);
 poly([[sh[0]+12,sh[1]],[sh[0]+34,sh[1]],[hip[0]+43,hip[1]+13],[hip[0]+18,hip[1]+13]],coatD);
 line([[sh[0]+2,sh[1]+6],[hip[0]+2,hip[1]+12]],4);
 limb([sh[0]+22,sh[1]+14],ha[1],o.el2??-.2,16);
 for(const h of ha)el(h[0],h[1],15,15,'#f6f3ea',INK,5);
 // head
 c.save();c.translate(hd[0],hd[1]);c.rotate(o.tilt||0);el(0,0,66,64,'#fbf9f2',INK,7);
 c.save();c.beginPath();c.ellipse(0,0,62,60,0,0,7);c.clip();el(34,14,74,80,null,'rgba(120,120,140,.22)',34);c.restore();
 const l=o.look||[6,0],m=o.mood||'calm';
 for(const sx of[-20,24]){const ex=sx+l[0],ey=6+l[1];if(o.blink){line([[ex-9,ey+2],[ex+9,ey+2]],5)}else if(m=='fear'){el(ex,ey,13,16,'#fff',INK,4);el(ex+l[0]*.35,ey+l[1]*.3,5,6,INK)}else{el(ex,ey,7,10.5,INK);el(ex+2,ey-4,2.4,3,'#fff')}}
 const b=m=='fear'?[-8,-2]:m=='worry'?[-5,3]:m=='flat'?[0,0]:[0,-1];
 line([[-32+l[0],-16+l[1]+(b[1]+(m=='worry'||m=='fear'?4:0))],[-10+l[0],-18+l[1]+b[0]]],5);line([[12+l[0],-18+l[1]+b[0]],[36+l[0],-16+l[1]+(b[1]+(m=='worry'||m=='fear'?4:0))]],5);
 const mx=3+l[0],my=34+l[1]*.6;c.strokeStyle=INK;c.lineWidth=5;c.beginPath();
 if(o.talk!=null){el(mx,my,9+4*o.talk,3+13*o.talk,'#6e2424',INK,4)}else if(m=='fear')el(mx,my,8,9,'#6e2424',INK,4);else if(m=='happy'){c.arc(mx,my-8,13,.3,2.84);c.stroke()}else if(m=='worry'){c.arc(mx,my+10,12,3.6,5.8);c.stroke()}else{c.moveTo(mx-10,my);c.lineTo(mx+10,my);c.stroke()}
 // beanie
 const hat=o.hat||'#ff7a1a';c.beginPath();c.moveTo(-64,-20);c.bezierCurveTo(-66,-92,64,-94,66,-20);c.closePath();c.fillStyle=hat;c.fill();c.lineWidth=7;c.strokeStyle=INK;c.stroke();
 c.save();c.clip();c.fillStyle='rgba(0,0,0,.16)';c.fillRect(26,-100,60,90);c.restore();
 rr(-72,-36,144,26,12,o.hatB||'#d95f0c',INK,6);if(!o.nopom)el(0,-82,15,14,'#fff3e2',INK,5);
 if(o.shiver)for(const k of[-1,1])line([[k*88,-14],[k*98,-2],[k*88,10],[k*98,22]],4,'#9fd4ff');
 c.restore();if(o.front)for(const h of ha)el(h[0],h[1],17,17,'#f6f3ea',INK,5);c.restore()}
// ---------- room interior (x -350..350, y -640..-20) ----------
function room(t,o={}){const L=o.light??1;c.save();rr(-350,-640,700,620,8,lg(-640,-20,'#4a3a30','#6b4f3a'));
 c.save();c.beginPath();c.rect(-350,-640,700,620);c.clip();
 for(let x=-350;x<350;x+=70){c.fillStyle='rgba(0,0,0,.13)';c.fillRect(x,-640,5,620);c.fillStyle='rgba(255,220,170,.05)';c.fillRect(x+6,-640,9,620)}
 for(let x=-322;x<350;x+=70)for(const y of[-618,-62])el(x+4,y,4,4,'#2c221c');
 c.fillStyle='#3a2a20';c.fillRect(-350,-52,700,40);for(let x=-350;x<350;x+=96){c.fillStyle='#4b3627';c.fillRect(x+3,-50,90,26)}
 // pipes inside
 c.fillStyle='#5f7f95';c.fillRect(-268,-640,26,60);rr(-276,-586,42,18,4,'#87a9bf',INK,4);
 // shelf
 rr(-330,-470,210,14,3,'#8a5a30',INK,5);const jar=['#c9483b','#e2b04a','#5f8f5a','#c9483b','#d8d2c0'];jar.forEach((k,i)=>{rr(-322+i*40,-520,31,48,5,k,INK,4);c.fillStyle='rgba(255,255,255,.35)';c.fillRect(-317+i*40,-514,5,34)});
 // tallies / picture
 rr(-86,-520,120,92,4,'#e9dfc6',INK,5);for(let i=0;i<(o.tally??3);i++){const r=Math.floor(i/14),k=i%14;line([[-76+k*7.6,-508+r*24],[-76+k*7.6,-492+r*24]],2.6,'#444')}
 // bunk
 rr(-340,-150,300,26,4,'#7a4c28',INK,6);line([[-326,-126],[-326,-54]],12);line([[-56,-126],[-56,-54]],12);
 if(!o.sleep){rr(-336,-186,290,40,16,'#a63d34',INK,6);rr(-334,-206,84,36,16,'#efe6d3',INK,5)}
 // ladder
 for(const x of[196,300])line([[x,-640],[x,-52]],13,'#22232a'),line([[x,-640],[x,-52]],6,'#9aa0ab');for(let y=-620;y<-60;y+=62){line([[196,y],[300,y]],12,'#22232a');line([[196,y],[300,y]],6,'#b6bcc6')}
 // bucket
 poly([[92,-112],[166,-112],[156,-50],[102,-50]],'#7f98a6',INK,6);c.beginPath();c.arc(129,-112,36,3.14,0);c.lineWidth=5;c.stroke();rr(88,-122,82,14,5,'#a9bfca',INK,5);
 // heater + fume pipe
 c.fillStyle='#4a4b52';c.fillRect(-6,-640,30,392);c.strokeStyle=INK;c.lineWidth=5;c.strokeRect(-6,-645,30,400);
 rr(-30,-258,104,206,10,'#454a55',INK,7);rr(-16,-196,76,84,6,'#1c1410',INK,5);const f=.82+.18*Math.sin(t*9)*Math.sin(t*5.3);if(o.heat!==0){c.fillStyle=`rgba(255,${120+40*f|0},30,.95)`;for(let i=0;i<4;i++){const x=-6+i*18;poly([[x-9,-116],[x,-116-(34+14*Math.sin(t*8+i*2))],[x+9,-116]],i%2?'#ffb23d':'#ff7a1a')}}
 for(let y=-190;y<-116;y+=19)line([[-14,y],[58,y]],4,'#2c2f36');el(2,-228,7,7,'#ff5a3a',INK,3);
 // lamp
 line([[-190,-640],[-190,-560]],5);poly([[-226,-540],[-154,-540],[-172,-572],[-208,-572]],'#2f5a58',INK,5);el(-190,-534,17,14,L>.3?'#fff2bd':'#6b6455',INK,4);
 if(o.inside)o.inside();
 c.fillStyle=`rgba(8,10,28,${(1-L)*.72})`;c.fillRect(-350,-640,700,620);
 glow(-190,-520,560,'255,178,84',.85*L);if(o.heat!==0)glow(22,-150,330,'255,110,30',.6*f);if(o.over)o.over();
 c.restore();c.strokeStyle=INK;c.lineWidth=30;c.strokeRect(-362,-652,724,644);c.strokeStyle='#8d97a5';c.lineWidth=16;c.strokeRect(-362,-652,724,644);c.strokeStyle='#c6d0dc';c.lineWidth=3;c.strokeRect(-367,-657,734,654);c.restore()}
// ---------- silo cutaway ----------
function silo(t,o={}){const above=o.above??30,top=-(652+above*100),flow=o.flow||0;
 // shell
 c.save();c.beginPath();c.moveTo(-1090,0);c.lineTo(-1090,-4250);c.quadraticCurveTo(0,-4950,1090,-4250);c.lineTo(1090,0);c.closePath();c.fillStyle='#7c7f88';c.fill();c.lineWidth=30;c.strokeStyle=INK;c.stroke();
 for(let y=-300;y>-4200;y-=380){c.fillStyle='rgba(0,0,0,.18)';c.fillRect(-1080,y,85,14);c.fillRect(995,y,85,14)}
 c.beginPath();c.moveTo(-1000,-10);c.lineTo(-1000,-4220);c.quadraticCurveTo(0,-4830,1000,-4220);c.lineTo(1000,-10);c.closePath();c.fillStyle=lg(-4600,-600,'#16171f','#2d2a30');c.fill();c.lineWidth=14;c.stroke();c.clip();
 // wheat
 c.beginPath();c.moveTo(-1000,0);c.lineTo(-1000,top+(o.dip?-90:0));for(let i=0;i<=20;i++){const x=-1000+i*100;c.lineTo(x,top+Math.sin(i*1.7)*14+(o.dip?-90+o.dip*Math.exp(-Math.pow((x-620)/330,2)):0))}c.lineTo(1000,0);c.closePath();c.save();c.clip();
 const p=c.createPattern(wheat,'repeat');p.setTransform(new DOMMatrix().translate(0,(t*flow)%512).scale(o.gs||1.6));c.fillStyle=p;c.fillRect(-1000,top-250,2000,-top+260);
 c.fillStyle=lh(-1000,1000,'rgba(40,20,0,.62)','rgba(40,20,0,.08)','rgba(40,20,0,.08)','rgba(40,20,0,.62)');c.fillRect(-1000,top-250,2000,-top+260);c.fillStyle=lg(top,0,'rgba(255,225,150,.2)','rgba(30,12,0,.5)');c.fillRect(-1000,top-250,2000,-top+260);
 glow(0,-330,1000,'255,160,60',.55);c.restore();
 if(o.hi){c.save();c.globalAlpha=o.hi;c.lineWidth=26;c.strokeStyle='#ffcf5a';c.beginPath();c.rect(-985,top+20,1970,-top-40);c.stroke();c.restore()}
 // shaft, pipes
 rr(168,-4700,160,4060,0,'#22252d',INK,14);for(const x of[196,300])line([[x,-4700],[x,-640]],9,'#8b93a0');for(let y=-4680;y<-640;y+=62)line([[196,y],[300,y]],8,'#a4acb8');
 if(o.frost)frost(o.frost);
 rr(-272,-4800,34,4150,0,'#5f86a0',INK,9);rr(-8,-4800,34,4150,0,'#54484a',INK,9);
 if(o.air)for(let y=-4700;y<-680;y+=170){const Y=-4700+((y+4700+t*420)%4020);poly([[-300,Y],[-210,Y],[-255,Y+60]],'#8fd6ff',INK,7)}
 if(o.fume)for(let y=0;y<4000;y+=170){const Y=-700-((y+t*420)%4000);poly([[-36,Y],[54,Y],[9,Y-60]],'#ff8a5c',INK,7)}
 c.restore();
 // roof door and pipe caps
 rr(150,-4665,200,110,10,'#a85a2a',INK,14);line([[175,-4610],[325,-4610]],10,'#5e2f13');
 for(const[x,k]of[[-255,'#5f86a0'],[9,'#54484a']]){rr(x-17,-4750,34,170,0,k,INK,10);poly([[x-50,-4750],[x+50,-4750],[x,-4805]],k,INK,10)}
 for(let i=0;i<6;i++){const q=(t*.35+i/6)%1;c.globalAlpha=.28*(1-q);el(9+q*320,-4830-q*330,40+q*130,34+q*100,'#c9c3c8');c.globalAlpha=1}
 // chute
 rr(1000,-330,250,170,8,'#8a5a38',INK,14);poly([[1230,-345],[1430,-215],[1430,-70],[1230,-160]],'#a06a40',INK,14);
 room(t,o.room||{})}
function frost(k){const r=rng(2);c.strokeStyle='#d8f1ff';for(let i=0;i<150;i++){const y=-4600+r()*3900,s=r()>.5?1:-1,x=s>0?176:320,L=(20+r()*55)*k;c.globalAlpha=.85;c.lineWidth=5;c.beginPath();c.moveTo(x,y);c.lineTo(x+s*L,y+(r()-.5)*50);c.moveTo(x+s*L*.5,y);c.lineTo(x+s*L*.8,y-22*k);c.stroke()}c.globalAlpha=1}
// ---------- outside ----------
function ground(y0=0,x0=-9000,x1=9000,seed=1){c.beginPath();c.moveTo(x0,y0+6000);for(let x=x0;x<=x1;x+=150)c.lineTo(x,y0+Math.sin(x*.0011+seed)*46+Math.sin(x*.0037)*18);c.lineTo(x1,y0+6000);c.closePath();c.fillStyle=lg(y0-60,y0+1400,'#aab4c8','#5d6880','#2e3547');c.fill();c.lineWidth=10;c.strokeStyle=INK;c.stroke()}
function siloOut(){c.beginPath();c.moveTo(-1090,60);c.lineTo(-1090,-4250);c.quadraticCurveTo(0,-4950,1090,-4250);c.lineTo(1090,60);c.closePath();c.fillStyle=lh(-1090,1090,'#565a66','#a2a5ae','#7d808b','#3c3f4b');c.fill();c.lineWidth=34;c.strokeStyle=INK;c.stroke();
 c.save();c.clip();for(let y=-300;y>-4300;y-=380){c.fillStyle='rgba(15,16,25,.35)';c.fillRect(-1100,y,2200,16)}const r=rng(8);for(let i=0;i<26;i++){c.fillStyle='rgba(20,20,30,.16)';c.fillRect(-1000+r()*2000,-4200+r()*2500,14+r()*26,300+r()*1100)}
 c.beginPath();c.moveTo(-1100,-4200);c.quadraticCurveTo(0,-4600,1100,-4200);c.lineTo(1100,-5200);c.lineTo(-1100,-5200);c.fillStyle='#dfe6f2';c.fill();c.lineWidth=20;c.stroke();c.restore();
 rr(150,-4665,200,120,10,'#a85a2a',INK,18);line([[700,-4200],[700,0]],16,'#262831');line([[820,-4200],[820,0]],16,'#262831');for(let y=-4150;y<0;y+=110)line([[700,y],[820,y]],12,'#262831');
 rr(1000,-330,250,170,8,'#8a5a38',INK,16);poly([[1230,-345],[1430,-215],[1430,-70],[1230,-160]],'#a06a40',INK,16)}
function car(x,y,s,d,col,lit=1){c.save();c.translate(x,y);c.scale(s*d,s);rr(-95,-58,190,44,14,col,INK,7);poly([[-55,-58],[-34,-96],[36,-96],[62,-58]],'#33405a',INK,7);el(-52,-12,20,20,'#222',INK,5);el(54,-12,20,20,'#222',INK,5);c.restore();if(lit){glow(x+d*100*s,y-38*s,150*s,'255,224,150',.9);glow(x-d*95*s,y-38*s,60*s,'255,40,30',.9)}}
function truck(x,y,s,d){c.save();c.translate(x,y);c.scale(s*d,s);rr(-150,-78,190,54,8,'#ff7a1a',INK,8);rr(20,-130,96,106,12,'#ff7a1a',INK,8);rr(110,-82,56,58,10,'#e2640c',INK,8);rr(44,-116,58,44,6,'#33405a',INK,6);el(-88,-20,27,27,'#222',INK,7);el(108,-20,27,27,'#222',INK,7);el(-88,-20,9,9,'#999');el(108,-20,9,9,'#999');c.restore();glow(x+d*175*s,y-52*s,230*s,'255,224,150',1)}
function dim(x1,y1,x2,y2,s,k,size=110,off=[0,0]){if(k<=.12)return;const mx=(x1+x2)/2,my=(y1+y2)/2,a=[lerp(mx,x1,k),lerp(my,y1,k)],b=[lerp(mx,x2,k),lerp(my,y2,k)];const an=Math.atan2(b[1]-a[1],b[0]-a[0]),z=size*.35;for(const[w,col]of[[size*.2,'#0b0b10'],[size*.09,'#fff']]){line([a,b],w,col);for(const[p,q]of[[a,an],[b,an+Math.PI]])line([[p[0]+z*Math.cos(q+.6),p[1]+z*Math.sin(q+.6)],p,[p[0]+z*Math.cos(q-.6),p[1]+z*Math.sin(q-.6)]],w,col)}
 c.save();c.translate(mx+off[0],my+off[1]);c.scale(k,k);c.font=`${size}px Head`;const w=c.measureText(s).width+size*.5;rr(-w/2,-size*.62,w,size*1.24,size*.2,'#fff',INK,size*.08);c.fillStyle=INK;c.textAlign='center';c.textBaseline='middle';c.fillText(s,0,size*.05);c.restore()}
function bubble(x,y,s,k,sz=54,tail=[-60,70]){if(k<=0)return;c.save();c.translate(x,y);c.scale(k,k);c.font=`${sz}px Hand`;const w=c.measureText(s).width+70;poly([[tail[0]*.3-18,30],[tail[0]*.3+26,30],tail],'#fff',INK,6);rr(-w/2,-50,w,96,40,'#fff',INK,6);poly([[tail[0]*.3-14,28],[tail[0]*.3+22,28],[tail[0]*.6,46]],'#fff');c.fillStyle=INK;c.textAlign='center';c.textBaseline='middle';c.fillText(s,0,0);c.restore()}
function hood(x,y,s,d,col,o={}){man({x,y,s,dir:d,hat:col,hatB:col,coat:col,coatD:'rgba(0,0,0,.25)',nopom:1,mood:o.mood||'worry',...o})}
