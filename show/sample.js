// UNITED MISTAKES - sample: cold open + round 1. Beats are written in order; S.now moves forward by itself.
const L=require('./lib/show.js'),{Show,D,U,LAVA,EASE,INK,TAU,clamp,lerp,mix,rng,text,width,rr,state,letter,ST,C,BODY}=L;
const W=1920,H=1080,S=new Show(),NAMES=Object.fromEntries(Object.entries(ST).map(([k,v])=>[k,v.name.toUpperCase()]));
const SZ=118,CHX=-430; // character scale; where the umpire chair stands
const cam=(x,y,z,d=.7,at=S.now,e='io')=>d?S.to('cam',{x,y,z},d,{at,e}):S.set('cam',{x,y,z},at);
const face=(k,f,at=S.now)=>S.set(k,{face:f},at), look=(k,x,y,d=.18,at=S.now)=>S.to(k,{lx:x,ly:y},d,{at});
const shake=(p,d=.5,at=S.now)=>S.fx.push({n:'shake',a:at,b:at+d,p});
const splash=(X,at,s=1)=>{S.fx.push({n:'splash',a:at,b:at+1.5,X,s});S.sfx('splash',at)};
const put=(k,x,o={},at=S.now)=>{S.set(k,{x,y:0,rot:0,on:1,burnt:0,lx:0,ly:0,sx:1,sy:1,a:1,hat:1,...o},at);S.set(k,{walk:false,face:o.face||'neutral',sweat:false,kick:false},at)};
const walk=(k,x,d,at=S.now)=>{S.set(k,{walk:true},at);S.to(k,{x},d,{at,e:'lin'});S.set(k,{walk:false},at+d);for(let q=at+.12;q<at+d;q+=.22)S.sfx('step',q)};
// spell a name out over the canyon, one letter at a time; each letter plays the next note of the scale
const spell=(k,step=.2,at=S.now)=>{const n=[...NAMES[k]].length,w={k,s:NAMES[k],pop:[],a:at,rot:'w'+k+S.words.length,brk:1e9,end:1e9};for(let i=0;i<n;i++){w.pop.push(at+i*step);S.sfx('note',at+i*step,{i})}S.words.push(w);S.set(w.rot,{r:0,dy:0},at);return w};
// the fall: a beat of silence, the word tips, everybody slides, splash, and out comes a slightly toasted state
const fall=(w,k,{hang=.55}={})=>{const n=w.s.length,x0=S.get(k,'x',S.now),t0=S.now+hang,T=.62;S.fn(w.rot,'r',T,u=>.95*Math.pow(u/T,2.4),t0);S.sfx('creak',t0-.1);
  S.fn(k,'rot',T,u=>.95*Math.pow(u/T,2.4),t0);S.fn(k,'x',T,u=>{const a=.95*Math.pow(u/T,2.4);return Math.cos(a)*x0},t0);S.fn(k,'y',T,u=>{const a=.95*Math.pow(u/T,2.4);return Math.sin(a)*x0},t0);
  const t1=t0+T,a=.95,X=Math.cos(a)*x0,Y=Math.sin(a)*x0,g=1500,vy=260,vx=70;w.brk=t1;w.end=t1+1.6;face(k,'scared',t0);S.set(k,{kick:true},t1);S.sfx('whistle',t0+.12,{d:1.05});
  const F=(-vy+Math.sqrt(vy*vy+2*g*(LAVA+150-Y)))/g;S.fn(k,'x',F,u=>X+vx*u,t1);S.fn(k,'y',F,u=>Y+vy*u+g*u*u/2,t1);S.fn(k,'rot',F,u=>a+u*3.4,t1);const t2=t1+F*.86;splash(X+vx*F,t2,1.25);shake(9,.4,t2);
  const t3=t1+F+.35;S.set(k,{burnt:1,rot:0},t3);face(k,'shock',t3);S.sfx('ow',t3);S.fn(k,'x',1.3,u=>X+vx*F-u*560,t3);S.fn(k,'y',1.3,u=>LAVA+60-1290*u+1500*u*u/2*.9,t3);S.fn(k,'rot',1.3,u=>-u*7,t3);S.fx.push({n:'smoke',a:t3,b:t3+1.9,k});S.set(k,{on:0},t3+1.3);
  S.now=t2+.55;return t2};
const out=()=>{const n=S.st('hud','n',S.now,50)-1;S.set('hud',{n:String(n)});S.set('hud',{pop:1});S.to('hud',{pop:0},.45);S.sfx('buzz')};
const gapTo=(g,d=1.1,at=S.now)=>{S.to('gap',{g},d,{at});S.sfx('rumble',at,{d});shake(7,d,at)};
S.set('gap',{g:5.5},0);S.set('hud',{n:'50',show:false,round:'',gap:''},0);S.set('hud',{pop:0,in:0},0);S.set('mode',{m:'canyon'},0);S.set('fade',{a:0},0);S.set('music',{m:'sneak'},0);
const DCY=-186;put('DC',CHX,{y:DCY},0);face('DC','flat',0);

/* ===== COLD OPEN ===== */
S.sfx('music',0,{m:'sneak'});put('TX',-120,{face:'smug'},0);cam(-230,-165,1.55,0,0);S.wait(.35);
S.say('DC','This is Texas.',{hold:.2});look('TX',.7,.1,.3);
let w=spell('TX',.17,S.now+.1);cam(150,-40,1.3,.8);S.wait(.35);S.say('DC','That is his name.',{hold:.3});
cam(360,330,1.3,.6);S.wait(.3);S.sfx('blub',S.now);S.say('DC','And that... is lava.',{hold:.45});
cam(380,40,1.45,.6);face('TX','happy');walk('TX',5*U-62,1.9);S.wait(.25);S.say('TX',"Everything's bigger in Texas!",{big:true,wait:false});S.wait(1.85);
face('TX','neutral');look('TX',.9,.2,.2);cam(560,20,1.75,.5);S.set('miss',{on:true,k:5},S.now+.35);S.sfx('ding',S.now+.35);S.wait(.9);S.say('DC','Everything... except the name.',{hold:.25});
face('TX','shock');look('TX',.2,1,.2);S.wait(.75);look('TX',0,0,.15);face('TX','scared');S.set('TX',{sweat:true});S.sfx('gulp');S.wait(.75);S.set('miss',{on:false});cam(470,190,1.25,.8,S.now+.5);
fall(w,'TX',{hang:.35});S.wait(.2);
/* rewind + title */
S.say('DC',"Okay. Let's go back two minutes.",{hold:.1});const rw=S.now;S.set('rew',{on:true},rw);S.sfx('rewind',rw,{d:.8});S.wait(.8);S.set('rew',{on:false});
S.set('mode',{m:'title'});S.sfx('title');S.wait(2.7);S.set('mode',{m:'canyon'});
/* ===== THE RULES ===== */
const ORDER=['ID','OR','WA','NV','CA','AZ','NM','CO','WY','MT','ND','SD','NE','KS','OK','LA','AR','MO','MN','WI','IL','MI','IN','KY','TN','MS','AL','GA','FL','SC','NC','VA','WV','MD','DE','NJ','PA','NY','CT','MA','VT','NH','ME','HI','AK','TX','UT','OH','IA','RI'];
const T0=S.now;S.set('gap',{g:4.5},T0);S.set('crowd',{on:true},T0);const pos={};ORDER.forEach((k,i)=>{const r=i%2;pos[k]=-690-(ORDER.length-1-i)*90;put(k,pos[k],{y:r?0:-26,face:['neutral','happy','smug','neutral','flat','happy'][i%6]},T0)});
put('RI',-600,{face:'happy'},T0);cam(-4700,-170,1.05,0);cam(-1000,-150,1.05,5.2,S.now,'io');S.wait(.35);
S.say('DC','Fifty states. One canyon.',{hold:.45});S.say('DC','The only bridge you get...',{hold:.15});S.say('DC','...is your own name.',{hold:.35});
cam(-520,-165,1.7,.7);S.wait(.55);look('RI',.7,-.8,.2);S.say('RI','Can I use my nickname?',{rate:1.25});look('DC',-.8,.8,.2);S.say('DC','No.',{hold:.3});S.say('RI','My full address?',{rate:1.25,hold:.2});face('RI','sad',S.now+.5);S.say('DC','NO.',{big:true,hold:.4});look('DC',0,0);
/* ===== ROUND 1 ===== */
S.set('gap',{g:3.2},S.now);cam(300,60,1.2,.8);S.set('hud',{show:true,round:'ROUND 1',gap:'4½ LETTERS WIDE'});S.to('hud',{in:1},.4,{e:'back'});gapTo(4.5,1.2,S.now+.35);S.wait(.5);S.say('DC','Round one. Four and a half letters wide.',{hold:.3});
const step=(k,from)=>{walk(k,-105,.8);S.set(k,{y:0});S.wait(.8)};
step('IA');look('IA',.8,.1);w=spell('IA',.24);cam(300,-60,1.5,.7);S.wait(1.15);face('IA','happy');walk('IA',4*U-62,1.5);S.wait(1.5);face('IA','neutral');look('IA',.9,.2);S.set('miss',{on:true,k:4});S.sfx('ding');
S.say('DC','Iowa. Four letters, three vowels.',{hold:.2});S.say('DC',"That's not a name. That's a yawn.",{hold:.2});look('IA',0,0);face('IA','sad');S.wait(.35);S.set('miss',{on:false});cam(360,170,1.25,.7,S.now+.3);fall(w,'IA');out();
cam(290,-60,1.45,.6);step('OH');w=spell('OH',.2);cam(300,-60,1.5,.7);S.wait(.9);face('OH','happy');walk('OH',4*U-62,1.4);S.wait(.1);S.say('OH',"I'm round on both ends and HI in the middle!",{wait:false,rate:.98});S.wait(3.0);S.set('miss',{on:true,k:4});S.sfx('ding');face('OH','neutral');look('OH',.9,.2);
S.say('DC','And short on the other side.',{hold:.25});look('OH',0,0);face('OH','shock');S.wait(.4);S.set('miss',{on:false});cam(360,170,1.25,.7,S.now+.3);fall(w,'OH');out();
cam(290,-60,1.45,.6);step('UT');w=spell('UT',.2);cam(300,-60,1.5,.7);S.wait(.9);walk('UT',4*U-62,1.3);S.wait(1.3);S.set('miss',{on:true,k:4});S.sfx('ding');face('UT','angry');look('UT',-.7,-.3);
S.say('UT',"Wait! My people are called UTAHNS. That's FIVE letters!",{rate:1.12,hold:.5});S.say('DC','Are you a people, or a place?',{hold:.4});look('UT',.6,.5);face('UT','sad');S.wait(.5);look('UT',0,0);S.say('UT','...a place.',{hold:.25});S.set('miss',{on:false});cam(360,170,1.25,.7,S.now+.1);fall(w,'UT',{hang:.25});out();
/* ===== HOOK INTO ROUND 2 ===== */
cam(440,60,1.2,.7);S.set('hud',{round:'ROUND 2',gap:'5½ LETTERS WIDE'},S.now+.4);gapTo(5.5,1.2,S.now+.4);S.wait(.3);S.say('DC','Forty-seven left. Round two: five and a half.',{hold:.3});
walk('TX',-170,.9);S.set('TX',{y:0});cam(-190,-120,2.0,.8);S.wait(.95);face('TX','smug');S.say('TX','Easy. T... E... X... A... S...',{hold:.15,rate:.8});face('TX','shock');look('TX',.8,.3);S.wait(.55);look('TX',0,0);S.set('TX',{sweat:true});S.say('TX','...Uh oh.',{hold:.5});S.to('fade',{a:1},.35,{e:'lin'});S.sfx('stop');S.wait(.35);
S.set('mode',{m:'end'});S.sfx('title');S.wait(2.6);const END=S.now;

/* ---------- drawing ---------- */
const order=()=>['DC',...ORDER];
function chars(x,t,X0,X1,behind){for(const k of order()){if(!S.get(k,'on',t,0)||t<0)continue;const cx=S.get(k,'x',t),cy=S.get(k,'y',t);if(cx<X0-260||cx>X1+260||cy>LAVA+420)continue;const wk=S.st(k,'walk',t,false),f=S.st(k,'face',t,'neutral'),bl=((t*.37+D.rng(k.charCodeAt(0)*31+k.charCodeAt(1))())%1)>.965?1:0,rot=S.get(k,'rot',t);
  state(x,k,{x:cx,y:cy,size:SZ,t,face:f,look:[S.get(k,'lx',t),S.get(k,'ly',t)],mouth:S.mouth(k,t),blink:bl,walk:wk?t*4.4:null,rot,pivot:Math.abs(rot)>.96?.55:0,burnt:S.get(k,'burnt',t),kick:S.st(k,'kick',t,false),sweat:S.st(k,'sweat',t,false),clip:k==='DC',noLegs:k==='DC',seed:k.charCodeAt(0)+k.charCodeAt(1)*3})}}
function words(x,t){for(const w of S.words){if(t<w.a||t>w.end)continue;const r=S.get(w.rot,'r',t);[...w.s].forEach((ch,i)=>{if(ch===' ')return;const p=clamp((t-w.pop[i])/.32);if(p<=0)return;const s=EASE.back(p);
  if(t<w.brk){x.save();x.rotate(r);const wob=Math.sin(t*3+i*.9)*1.6;letter(x,ch,w.k,{x:i*U,y:L.LH*U+wob,u:U,s,sy:1+(1-p)*.3});x.restore()}
  else{const u=t-w.brk,a=.95,q=rng(i*7+w.k.charCodeAt(0)),vx=(q()-.35)*240,vy=120+q()*160,lx=(i+.5)*U,ly=L.LH*U/2,X=Math.cos(a)*lx-Math.sin(a)*ly+vx*u,Y=Math.sin(a)*lx+Math.cos(a)*ly+vy*u+750*u*u;if(Y<LAVA+260){letter(x,ch,w.k,{x:X-U/2,y:Y+L.LH*U/2,u:U,rot:a+(q()-.5)*7*u,hot:clamp((Y-LAVA+120)/200)})}}})}}
function fxBack(x,t){for(const f of S.fx)if(f.n==='smoke'&&t>=f.a&&t<f.b){const n=14;for(let i=0;i<n;i++){const b=f.a+i*.07,u=t-b;if(u<0||u>.8||b>f.a+1.3)continue;const X=S.get(f.k,'x',b),Y=S.get(f.k,'y',b)-60;x.globalAlpha=.5*(1-u/.8);x.fillStyle=i%3?'#5d5468':'#8b8296';x.beginPath();x.arc(X,Y-u*50,14+u*46,0,TAU);x.fill()}x.globalAlpha=1}}
function fxFront(x,t){for(const f of S.fx)if(f.n==='splash'&&t>=f.a&&t<f.b){const u=t-f.a,q=rng(Math.round(f.a*97));for(let i=0;i<34;i++){const an=-Math.PI/2+(q()-.5)*1.5,v=(420+q()*760)*f.s,X=f.X+Math.cos(an)*v*u*.8,Y=LAVA+30+Math.sin(an)*v*u+1150*u*u,r=(7+q()*19)*(1-u/1.6);if(Y<LAVA+70&&r>0){x.fillStyle=['#ffd23f','#ff8a1f','#ff5312'][i%3];x.strokeStyle='#8a2208';x.lineWidth=3;x.beginPath();x.arc(X,Y,r,0,TAU);x.fill();x.stroke()}}
  if(u<.5){x.strokeStyle='#fff3b0';x.lineWidth=10*(1-u/.5);x.beginPath();x.ellipse(f.X,LAVA+36,60+u*420,14+u*40,0,0,TAU);x.stroke()}}}
function canyon(x,t){let z=S.get('cam','z',t,1),cx=S.get('cam','x',t),cy=S.get('cam','y',t);for(const f of S.fx)if(f.n==='shake'&&t>=f.a&&t<f.b){const k=f.p*(1-(t-f.a)/(f.b-f.a));cx+=Math.sin(t*71)*k;cy+=Math.cos(t*83)*k}
  L.sky(x,W,H,t,cx);const X0=cx-W/2/z,X1=cx+W/2/z,g=S.get('gap','g',t)*U;x.save();x.translate(W/2,H/2);x.scale(z,z);x.translate(-cx,-cy);
  const gl=x.createLinearGradient(0,LAVA-560,0,LAVA);gl.addColorStop(0,'rgba(255,140,40,0)');gl.addColorStop(1,'rgba(255,150,40,.62)');x.fillStyle=gl;x.fillRect(X0,LAVA-560,X1-X0,560);L.lava(x,X0,X1,t,false);
  if(X1>g-40){L.cliff(x,g,1,X0,X1,4);sign(x,g+185)}if(X0<40){L.cliff(x,0,-1,X0,X1,9);if(X0<CHX+90&&X1>CHX-90)L.chair(x,CHX)}
  words(x,t);if(S.st('miss','on',t,false)){const n=S.get('miss','k',t,4);const k=.6+.4*Math.sin(t*10);x.save();x.setLineDash([16,12]);x.strokeStyle='#ff2e4d';x.lineWidth=8;x.globalAlpha=k;rr(x,n*U+8,4,g-n*U-16,L.LH*U-8,10);x.stroke();x.restore();text(x,'½',(n*U+g)/2,L.LH*U*.68,64,{f:'big',align:'center',fill:'#fff',stroke:'#ff2e4d',sw:9})}
  fxBack(x,t);chars(x,t,X0,X1);L.embers(x,X0,X1,t);L.lava(x,X0,X1,t,true);fxFront(x,t);x.restore();
  const v=x.createLinearGradient(0,H*.72,0,H);v.addColorStop(0,'rgba(255,120,30,0)');v.addColorStop(1,'rgba(255,120,30,.16)');x.fillStyle=v;x.fillRect(0,H*.72,W,H*.28);
  const toS=(a,b)=>[(a-cx)*z+W/2,(b-cy)*z+H/2];for(const l of S.lines)if(t>=l.a&&t<l.b){const k=l.who,top=(D.groundY(k)-D.headTop(k)[1]+(k==='TX'||k==='DC'?.36:.2))*SZ*BODY(k);let [px,py]=toS(S.get(k,'x',t)+(k==='TX'?20:0),S.get(k,'y',t)-top);const host=k==='DC'&&S.st('hud','show',t,false);if(host||px<-80||px>W+80||py<-60){const q=EASE.back(clamp((t-l.a)/.2))*(t>l.b-.12?clamp((l.b-t)/.12):1),hx=k==='DC'||px<W/2?172:W-172,hy=k==='DC'?930:470,R=112;if(q>0){x.save();x.beginPath();x.arc(hx,hy,R*q,0,TAU);x.fillStyle='#ffd23f';x.fill();x.lineWidth=11;x.strokeStyle=INK;x.stroke();x.clip();state(x,k,{x:hx+8,y:hy+118*q,size:215*q*(k==='DC'?1:.8),t,face:S.st(k,'face',t,'flat'),mouth:S.mouth(k,t),look:[.4,-.1],noLegs:true});x.restore()}L.bubble(x,{...l,side:0,pip:true},hx+R+34,hy-10,t,W,H)}else L.bubble(x,l,px,py,t,W,H)}
  hud(x,t)}
function sign(x,X){x.save();x.translate(X,0);x.strokeStyle=INK;x.lineWidth=8;x.fillStyle='#8a5a3b';rr(x,-9,-150,18,150,4);x.fill();x.stroke();x.fillStyle='#fff6df';rr(x,-118,-236,236,104,14);x.fill();x.stroke();text(x,'THE OTHER',0,-192,36,{f:'big',align:'center',fill:INK});text(x,'SIDE',0,-150,36,{f:'big',align:'center',fill:'#e4002b'});x.restore()}
function hud(x,t){if(!S.st('hud','show',t,false))return;const k=S.get('hud','in',t),p=S.get('hud','pop',t);x.save();x.translate(0,-170*(1-k));L.pill(x,48,44,330,104,p>.02?'#ff2e4d':'#2a2560');text(x,'STATES LEFT',76,82,27,{fill:'#ffd98a'});const n=S.st('hud','n',t,'50');x.save();x.translate(322,96);x.scale(1+p*.5,1+p*.5);text(x,n,0,30,76,{f:'big',align:'center',fill:'#fff',stroke:INK,sw:6});x.restore();text(x,S.st('hud','round',t,''),76,130,38,{f:'big',fill:'#fff'});
  const s=S.st('hud','gap',t,''),w=width(s,46,'big')+76;L.pill(x,W/2-w/2,44,w,92,'#ffd23f');text(x,s,W/2,107,46,{f:'big',align:'center',fill:INK});x.restore()}
function title(x,t,end){const a=S.steps['mode.m'].find(q=>q[1]===(end?'end':'title'))[0],u=t-a;const g=x.createRadialGradient(W/2,H/2,80,W/2,H/2,1150);g.addColorStop(0,'#ffb13d');g.addColorStop(1,'#e8431f');x.fillStyle=g;x.fillRect(0,0,W,H);x.save();x.translate(W/2,H/2);x.rotate(t*.12);x.fillStyle='rgba(255,226,120,.26)';for(let i=0;i<12;i++){x.rotate(TAU/12);x.beginPath();x.moveTo(0,0);x.lineTo(-170,-1500);x.lineTo(170,-1500);x.fill()}x.restore();
  const row=(s,y,z,at,o)=>{const k=EASE.back(clamp((u-at)/.28));if(k<=0)return;x.save();x.translate(W/2,y);x.scale(k,k);text(x,s,0,0,z,{f:'big',align:'center',stroke:INK,sw:z*.09,shadow:[0,z*.09,INK],...o});x.restore()};
  if(!end){row('UNITED MISTAKES',190,64,0,{fill:'#fff'});row('US STATES USE THEIR',420,120,.12,{fill:'#fff'});row('NAMES AS A BRIDGE',590,152,.3,{fill:'#ffd23f'});row('OVER LAVA',735,104,.5,{fill:'#fff'});}
  else{row('Can YOUR name cross?',330,118,.05,{fill:'#fff'});row('Count your letters and comment your state',455,58,.3,{fill:'#ffd23f'});}
  const cast=end?['TX','FL','PA','RI','CA','NY','MA']:['TX','OH','IA','RI','UT','FL','NY'];cast.forEach((k,i)=>{const p=EASE.back(clamp((u-.35-i*.06)/.35));if(p>0)state(x,k,{x:300+i*220,y:1050+(1-p)*420,size:150,t,face:end?['scared','happy','smug','sad','smug','angry','flat'][i]:['smug','happy','neutral','happy','angry','happy','flat'][i],look:[Math.sin(t*1.7+i)*.6,0]})})}
function draw(x,t){x.setTransform(1,0,0,1,0,0);const m=S.st('mode','m',t,'canyon');if(m==='title')title(x,t);else if(m==='end')title(x,t,true);else canyon(x,t);
  if(S.st('rew','on',t,false)){x.fillStyle='rgba(20,20,40,.35)';x.fillRect(0,0,W,H);const q=rng(Math.floor(t*30));for(let i=0;i<26;i++){x.fillStyle=`rgba(255,255,255,${.08+q()*.22})`;x.fillRect(0,q()*H,W,2+q()*16)}text(x,'<<',W/2,H/2+90,260,{f:'big',align:'center',fill:'#fff',stroke:INK,sw:18})}
  const f=S.get('fade','a',t,0);if(f>0&&m!=='end'){x.fillStyle=`rgba(29,22,51,${f})`;x.fillRect(0,0,W,H)}}
module.exports={W,H,FPS:30,END,S,draw};
