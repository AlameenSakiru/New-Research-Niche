// Timeline + stage: write a scene as a list of beats, get deterministic frames (any frame can be drawn on its own)
const D=require('./draw.js'),{INK,TAU,clamp,lerp,mix,rng,text,width,wrap,rr}=D;
const EASE={lin:t=>t,in:t=>t*t,out:t=>1-(1-t)*(1-t),io:t=>t<.5?2*t*t:1-Math.pow(-2*t+2,2)/2,back:t=>{const c=1.9;return 1+(c+1)*Math.pow(t-1,3)+c*Math.pow(t-1,2)},el:t=>t===0||t===1?t:Math.pow(2,-9*t)*Math.sin((t*8-.75)*TAU/3)+1,bounce:t=>{const n=7.5625,d=2.75;return t<1/d?n*t*t:t<2/d?n*(t-=1.5/d)*t+.75:t<2.5/d?n*(t-=2.25/d)*t+.9375:n*(t-=2.625/d)*t+.984375}};
// bigger states get deeper voices
const pitch=k=>D.ST[k]?Math.round(lerp(390,96,clamp((D.BODY(k)-.5)/.92))*(.92+.16*rng(k.charCodeAt(0)*7+k.charCodeAt(1))())):220;
class Show{
  constructor(){const v=process.env.VOICE;const J=f=>{try{return JSON.parse(require('fs').readFileSync(v+'/'+f))}catch(e){return {}}};this.real=v?J('durations.json'):{};this.env=v?J('lips.json'):{};this.now=0;this.tr={};this.steps={};this.audio=[];this.fx=[];this.lines=[];this.words=[];this.seed=1}
  key(id,p){return id+'.'+p}
  get(id,p,t,def=0){const a=this.tr[this.key(id,p)];if(!a)return def;let v=null;for(const s of a){if(t<s.a)break;v=s}if(!v)return def;if(v.f)return v.f(Math.min(t,v.b)-v.a);return t>=v.b?v.to:lerp(v.from,v.to,EASE[v.e](clamp((t-v.a)/(v.b-v.a||1e-6))))}
  _push(id,p,s){const k=this.key(id,p),a=this.tr[k]||(this.tr[k]=[]);a.push(s);a.sort((x,y)=>x.a-y.a)}
  set(id,o,at=this.now){for(const p in o){if(typeof o[p]==='number')this._push(id,p,{a:at,b:at,from:o[p],to:o[p],e:'lin'});else{const k=this.key(id,p),a=this.steps[k]||(this.steps[k]=[]);a.push([at,o[p]]);a.sort((x,y)=>x[0]-y[0])}}}
  st(id,p,t,def){const a=this.steps[this.key(id,p)];let v=def;if(a)for(const [k,q] of a){if(t+1e-6>=k)v=q;else break}return v}
  to(id,o,d=.5,{at=this.now,e='io'}={}){for(const p in o)this._push(id,p,{a:at,b:at+d,from:this.get(id,p,at),to:o[p],e})}
  fn(id,p,d,f,at=this.now){this._push(id,p,{a:at,b:at+d,f,from:0,to:0})}
  wait(d){this.now+=d;return this}
  sfx(n,at=this.now,o={}){this.audio.push({t:+at.toFixed(3),n,...o})}
  // speech: a bubble over the speaker; mouth moves on the syllables; returns its length
  say(who,s,{at=this.now,hold=.35,big=false,rate=1,wait=true,side=0,mute=false,cut=0}={}){const syl=[];let t=at+.06;for(const w of s.split(' ')){const n=Math.max(1,(w.toLowerCase().match(/[aeiouy]+/g)||[]).length);for(let i=0;i<n;i++){syl.push(+t.toFixed(3));t+=.125/rate}t+=/[.!?…]$/.test(w)?.3/rate:/,$/.test(w)?.17/rate:.045/rate}
    const real=this.real[this.lines.length+1];if(real){const k=(real-.06)/(t-at-.06);for(let i=0;i<syl.length;i++)syl[i]=+(at+.06+(syl[i]-at-.06)*k).toFixed(3);t=at+real} // a real recording sets the pace
    const talk=t,end=t+hold;this.lines.push({who,s,a:at,talk,b:end,syl,big,side,env:this.env[this.lines.length+1]});if(cut){const c=at+cut;this.lines[this.lines.length-1].b=c;this.lines[this.lines.length-1].talk=Math.min(talk,c);for(let i=syl.length-1;i>=0;i--)if(syl[i]>c-.06)syl.splice(i,1);if(!syl.length)syl.push(at+.06);if(!mute)this.audio.push({t:at,n:'voice',who,s,syl,id:this.lines.length,p:pitch(who)});if(wait)this.now=c;return cut}
    if(!mute)this.audio.push({t:at,n:'voice',who,s,syl,id:this.lines.length,p:pitch(who)});if(wait)this.now=end;return end-at}
  mouth(who,t){for(const l of this.lines)if(l.who===who&&t>=l.a&&t<l.talk){if(l.env)return .1+.9*clamp(l.env[Math.floor((t-l.a)*30)]||0);let m=0;for(const s of l.syl)if(t>=s&&t<s+.13)m=Math.sin((t-s)/.13*Math.PI);return .12+m*.75}return 0}
}
/* ---------- the canyon set ---------- */
const U=130,LAVA=430; // px per letter, lava level below the cliff tops
const P=rng(11),EMB=[...Array(46)].map(()=>[P(),P(),P(),P()]),BUB=[...Array(16)].map(()=>[P(),P(),P(),P()]);
function sky(x,W,H,t,cx,dark=0){const g=x.createLinearGradient(0,0,0,H);g.addColorStop(0,mix('#2a2560',INK,dark));g.addColorStop(.45,mix('#8a4a94',INK,dark));g.addColorStop(.72,mix('#ff8b6a',INK,dark*.7));g.addColorStop(1,'#ffc36b');x.fillStyle=g;x.fillRect(0,0,W,H);
  x.fillStyle='rgba(255,236,190,.9)';x.beginPath();x.arc(W*.76-cx*.02,H*.42,86,0,TAU);x.fill();x.fillStyle='rgba(255,236,190,.16)';x.beginPath();x.arc(W*.76-cx*.02,H*.42,150,0,TAU);x.fill();
  const r=rng(5);x.fillStyle='rgba(255,255,255,.75)';for(let i=0;i<46;i++){const a=r()*W,b=r()*H*.34,s=1+r()*2;x.globalAlpha=.35+.5*Math.abs(Math.sin(t*1.5+i));x.fillRect(a,b,s,s)}x.globalAlpha=1;
  for(const [col,par,base,sc,sd] of [['#7d4590',.05,.66,.7,3],['#6a3a80',.1,.74,1,8],['#553073',.18,.83,1.25,21]]){const q=rng(sd);x.fillStyle=mix(col,INK,dark);let X=-((cx*par)%2600+2600)%2600-300;x.beginPath();x.moveTo(-50,H);for(let k=0;k<2;k++)for(let i=0;i<9;i++){const w=(130+q()*220)*sc,h=(60+q()*170)*sc,y=H*base;x.lineTo(X,y);x.lineTo(X+w*.12,y-h);x.lineTo(X+w*.38,y-h-8);x.lineTo(X+w*.8,y-h+4);x.lineTo(X+w*.95,y);X+=w+60*sc+q()*120*sc}x.lineTo(W+3000,H);x.closePath();x.fill()}}
function lavaTop(X,t,k){return Math.sin(X*.011+t*1.5+k)*9+Math.sin(X*.027-t*2.1+k*2)*5}
function lava(x,X0,X1,t,front){const L=front?[[34,'#ff7a1a',2.4],[78,'#ff5312',4.1],[150,'#d93a10',6]]:[[-16,'#ffd23f',0],[4,'#ff9d1f',1.2]];
  for(const [dy,c,k] of L){x.fillStyle=c;x.beginPath();x.moveTo(X0,LAVA+1400);for(let X=X0;X<=X1+24;X+=24)x.lineTo(X,LAVA+dy+lavaTop(X,t,k));x.lineTo(X1+24,LAVA+1400);x.closePath();x.fill();if(!front&&dy<0){x.strokeStyle='#fff3b0';x.lineWidth=5;x.beginPath();for(let X=X0;X<=X1+24;X+=24)x[X===X0?'moveTo':'lineTo'](X,LAVA+dy+lavaTop(X,t,k));x.stroke()}}
  if(front)for(const [a,b,c,d] of BUB){const w=X1-X0,p=(t*(.35+c*.3)+d)%1,X=X0+((a*3000-X0)%w+w)%w,r=(10+b*20)*Math.sin(Math.min(1,p*1.25)*Math.PI*.5);if(p<.82){x.fillStyle='#ffb23d';x.strokeStyle='#ffe28a';x.lineWidth=4;x.beginPath();x.arc(X,LAVA+34+lavaTop(X,t,2.4)-r*.35,r,Math.PI,0);x.closePath();x.fill();x.stroke()}else{x.strokeStyle='#ffe28a';x.lineWidth=4;for(let i=0;i<5;i++){const q=Math.PI*(1.12+i*.19),R=r+(p-.82)*160;x.beginPath();x.arc(X+Math.cos(q)*R,LAVA+34+Math.sin(q)*R,3.5,0,TAU);x.stroke()}}}}
function cliff(x,edge,dir,X0,X1,seed){ // dir=-1: land to the left of the edge; +1: to the right
  const far=dir<0?X0-80:X1+80,q=rng(seed),pts=[];for(let i=0;i<=12;i++)pts.push([edge-dir*(-1)*0+dir*(i?14+q()*46+i*5:0),i*110]);
  const path=()=>{x.beginPath();x.moveTo(far,0);x.lineTo(edge,0);for(const [a,b] of pts.slice(1)){x.lineTo(a,b-34);x.lineTo(a+dir*10,b)}x.lineTo(far,1400);x.closePath()};
  x.lineJoin='round';path();x.fillStyle='#b4532f';x.fill();x.save();x.clip();const cols=['#c9653a','#a84a2b','#bf5a34','#97412a','#b4532f','#8a3a27'];for(let i=0;i<13;i++){x.fillStyle=cols[i%6];x.beginPath();x.moveTo(X0-100,60+i*92);for(let X=X0-100;X<=X1+100;X+=60)x.lineTo(X,60+i*92+Math.sin(X*.013+i*2)*13);x.lineTo(X1+100,60+(i+1)*92+20);x.lineTo(X0-100,60+(i+1)*92+20);x.fill()}
  const g=x.createLinearGradient(edge,0,edge+dir*190,0);g.addColorStop(0,'rgba(255,140,40,.55)');g.addColorStop(1,'rgba(255,140,40,0)');x.fillStyle=g;x.fillRect(X0-100,0,X1-X0+200,1400);x.fillStyle='#f3b65c';x.fillRect(X0-100,-4,X1-X0+200,34);x.fillStyle='#ffd98a';x.fillRect(X0-100,-4,X1-X0+200,11);x.restore();path();x.strokeStyle=INK;x.lineWidth=9;x.stroke()}
function embers(x,X0,X1,t){for(const [a,b,c,d] of EMB){const w=X1-X0,p=(t*(.12+b*.16)+d)%1,X=X0+((a*4000-X0)%w+w)%w+Math.sin(t*2+a*20)*16,y=LAVA-p*560;x.globalAlpha=(1-p)*.9;x.fillStyle=c>.5?'#ffd23f':'#ff8a3d';x.beginPath();x.arc(X,y,2.5+c*3.5,0,TAU);x.fill()}x.globalAlpha=1}
function chair(x,X){x.save();x.translate(X,0);x.strokeStyle=INK;x.lineCap='round';x.lineJoin='round';for(const [w,c] of [[17,INK],[9,'#f1f3f8']]){x.lineWidth=w;x.strokeStyle=c;x.beginPath();x.moveTo(-58,0);x.lineTo(-40,-170);x.moveTo(58,0);x.lineTo(40,-170);for(let i=1;i<4;i++){x.moveTo(-58+i*4.6,-i*42);x.lineTo(58-i*4.6,-i*42)}x.stroke()}x.fillStyle='#e4002b';x.strokeStyle=INK;x.lineWidth=7;rr(x,-66,-186,132,26,9);x.fill();x.stroke();x.restore()}
/* ---------- speech bubbles, HUD ---------- */
function bubble(x,l,px,py,t,W,H,col){const size=l.big?54:42,max=l.big?760:620,L=wrap(l.s,size,max),w=Math.max(...L.map(s=>width(s,size)))+64,h=L.length*size*1.16+44;const k=EASE.back(clamp((t-l.a)/.2))*(t>l.b-.12?clamp((l.b-t)/.12):1);if(k<=0)return;
  let bx=clamp(px+(l.side||0),w/2+40,W-w/2-40),by=clamp(py-h-34,48,H-h-60);if(l.pip){bx=px+w/2;by=py-h/2}else if(py-h-34<48){const right=px+w+150<W||px<W/2;bx=clamp(px+(right?1:-1)*(w/2+150),w/2+40,W-w/2-40);by=clamp(py+40,48,H-h-60)}const ax=l.pip?bx-w/2:bx,ay=l.pip?by+h/2:by+h;x.save();x.translate(ax,ay);x.scale(k,k);x.translate(-ax,-ay);const tx=clamp(px,bx-w/2+60,bx+w/2-60);const tail=o=>{x.beginPath();if(l.pip){x.moveTo(bx-w/2+4,by+h/2-22);x.lineTo(bx-w/2-34,by+h/2+6);x.lineTo(bx-w/2+4,by+h/2+22)}else{x.moveTo(tx-22,by+h-o);x.lineTo(tx+(px-tx)*.5,by+h+34);x.lineTo(tx+22,by+h-o)}x.closePath()};
  const shape=()=>{x.beginPath();x.roundRect(bx-w/2,by,w,h,30)};x.lineJoin='round';x.strokeStyle=INK;x.lineWidth=14;shape();x.stroke();tail(4);x.stroke();x.fillStyle='#fff';shape();x.fill();tail(6);x.fill();
  const shown=Math.max(1,Math.ceil(l.s.length*clamp((t-l.a+.12)/Math.max(.3,l.talk-l.a))));let n=0;L.forEach((s,i)=>{const cut=clamp(shown-n,0,s.length);text(x,s.slice(0,cut),bx-width(s,size)/2,by+28+size*(i*1.16+.78),size,{fill:INK});n+=s.length+1});x.restore()}
function pill(x,X,Y,w,h,fill){x.fillStyle=INK;rr(x,X-6,Y-6,w+12,h+12,30);x.fill();x.fillStyle=fill;rr(x,X,Y,w,h,24);x.fill()}
module.exports={...D,D,Show,EASE,U,LAVA,sky,lava,cliff,embers,chair,bubble,pill,lavaTop};
