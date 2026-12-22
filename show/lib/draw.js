// Drawing kit: text, state characters, letter blocks, props. Everything is vector and drawn from code.
const {createCanvas,Path2D}=require('@napi-rs/canvas'),fs=require('fs'),path=require('path'),ot=require('opentype.js');
const root=path.join(__dirname,'..'),rd=f=>{const b=fs.readFileSync(path.join(root,f));return ot.parse(b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength))};
const FONT={big:rd('fonts/TitanOne.woff'),ui:rd('fonts/Fredoka-600.woff')};
const ST=JSON.parse(fs.readFileSync(path.join(root,'assets/states.json')));
const INK='#1d1633',TAU=Math.PI*2;
const AREA={AL:52.4,AK:665.4,AZ:114,AR:53.2,CA:163.7,CO:104.1,CT:5.5,DE:2.5,FL:65.8,GA:59.4,HI:10.9,ID:83.6,IL:57.9,IN:36.4,IA:56.3,KS:82.3,KY:40.4,LA:52.4,ME:35.4,MD:12.4,MA:10.6,MI:96.7,MN:86.9,MS:48.4,MO:69.7,MT:147,NE:77.3,NV:110.6,NH:9.3,NJ:8.7,NM:121.6,NY:54.6,NC:53.8,ND:70.7,OH:44.8,OK:69.9,OR:98.4,PA:46.1,RI:1.5,SC:32,SD:77.1,TN:42.1,TX:268.6,UT:84.9,VT:9.6,VA:42.8,WA:71.3,WV:24.2,WI:65.5,WY:97.8};
const BODY=k=>k==='DC'?.66:Math.max(.5,Math.min(1.42,Math.pow(AREA[k]/72,.2)));
// base colour, second colour (letters use the base)
const C={AL:['#e8edf5','#c8102e'],AK:['#1b3a6b','#ffc93c'],AZ:['#e2703a','#ffd34d'],AR:['#d6284b','#ffffff'],CA:['#f7c948','#b5542c'],CO:['#2f6fd0','#ffd23f'],CT:['#35528f','#e9e4cf'],DE:['#7fc0c9','#e6c98f'],DC:['#ffffff','#e4002b'],FL:['#ff8a3d','#ffffff'],GA:['#f59a7e','#b22234'],HI:['#27b9c2','#ff6fa3'],ID:['#c98b3c','#7a4f1d'],IL:['#4f86e8','#f4d35e'],IN:['#223a8f','#ffd23f'],IA:['#ffd23f','#3a9d4a'],KS:['#f2b632','#6b3f1d'],KY:['#2f8f7a','#ffffff'],LA:['#7a3fb0','#ffd23f'],ME:['#1f7a56','#e4572e'],MD:['#e9b320','#c8102e'],MA:['#b3203c','#ffffff'],MI:['#2d86d1','#ffffff'],MN:['#5cc4ea','#143c6b'],MS:['#c8354a','#ffd98a'],MO:['#d9483b','#3a64b0'],MT:['#58a9e0','#f6e27f'],NE:['#e4572e','#ffd23f'],NV:['#8a4fe0','#ffd23f'],NH:['#8d9bb0','#ffffff'],NJ:['#e8b765','#3a64b0'],NM:['#ffcf33','#d6284b'],NY:['#2b4694','#ffcc00'],NC:['#3f78c9','#e0314b'],ND:['#d9a441','#1b3a6b'],OH:['#e0314b','#ffffff'],OK:['#3fb0df','#c98b3c'],OR:['#2c8a4a','#ffd23f'],PA:['#2856b8','#ffd23f'],RI:['#fff3d6','#2856b8'],SC:['#27477d','#ffffff'],SD:['#4db7c9','#ffd23f'],TN:['#e23a33','#ffffff'],TX:['#e0314b','#ffffff'],UT:['#ff9d5c','#fff2df'],VT:['#4aa564','#fff2a8'],VA:['#3559ad','#ffffff'],WA:['#17865a','#ffffff'],WV:['#3d6bb3','#f2b632'],WI:['#ffc93c','#d98a00'],WY:['#8a5a3b','#ffffff']};
const lerp=(a,b,t)=>a+(b-a)*t, clamp=(v,a=0,b=1)=>Math.max(a,Math.min(b,v));
const hex=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)), mix=(a,b,t)=>{const A=hex(a),B=hex(b);return '#'+A.map((v,i)=>Math.round(lerp(v,B[i],t)).toString(16).padStart(2,'0')).join('')};
const lum=h=>{const [r,g,b]=hex(h);return (.299*r+.587*g+.114*b)/255};
const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};

/* ---------- text ---------- */
const gc=new Map();
function glyph(f,ch){const id=f+ch;let g=gc.get(id);if(!g){const F=FONT[f],G=F.charToGlyph(ch);const p=G.getPath(0,0,100);g={adv:G.advanceWidth/F.unitsPerEm*100,p:new Path2D(p.toPathData(2)),b:p.getBoundingBox()};gc.set(id,g)}return g}
const width=(s,size,f='ui',sp=0)=>[...s].reduce((a,c)=>a+glyph(f,c).adv*size/100+sp,0)-sp;
function text(x,s,px,py,size,{f='ui',fill='#fff',stroke,sw=0,align='left',sp=0,shadow}={}){
  let w=width(s,size,f,sp),X=align==='center'?px-w/2:align==='right'?px-w:px;const k=size/100;
  const run=(fn)=>{let q=X;for(const c of s){const g=glyph(f,c);x.save();x.translate(q,py);x.scale(k,k);fn(g);x.restore();q+=g.adv*k+sp}};
  if(shadow){x.save();x.translate(shadow[0],shadow[1]);x.fillStyle=shadow[2];x.strokeStyle=shadow[2];x.lineJoin='round';x.lineWidth=sw*2/k;run(g=>{if(sw)x.stroke(g.p);x.fill(g.p)});x.restore()}
  if(stroke){x.strokeStyle=stroke;x.lineJoin='round';x.lineWidth=sw*2/k;run(g=>x.stroke(g.p))} x.fillStyle=fill;run(g=>x.fill(g.p));return w}
const wrap=(s,size,max,f='ui')=>{const L=[];let l='';for(const w of s.split(' ')){const t=l?l+' '+w:w;if(width(t,size,f)>max&&l){L.push(l);l=w}else l=t}if(l)L.push(l);return L};
function rr(x,a,b,w,h,r){x.beginPath();x.roundRect(a,b,w,h,r)}

/* ---------- state characters ---------- */
function roundPoly(r,rad){const p=new Path2D(),n=r.length;for(let i=0;i<n;i++){const a=r[(i+n-1)%n],b=r[i],c=r[(i+1)%n];const l1=Math.hypot(a[0]-b[0],a[1]-b[1])||1e-6,l2=Math.hypot(c[0]-b[0],c[1]-b[1])||1e-6,d=Math.min(rad,l1*.48,l2*.48);
  const s=[b[0]+(a[0]-b[0])*d/l1,b[1]+(a[1]-b[1])*d/l1],e=[b[0]+(c[0]-b[0])*d/l2,b[1]+(c[1]-b[1])*d/l2]; i?p.lineTo(...s):p.moveTo(...s);p.quadraticCurveTo(b[0],b[1],e[0],e[1])}p.closePath();return p}
const pc={};const bodyPath=k=>pc[k]||(pc[k]=(()=>{const p=new Path2D();for(const r of ST[k].rings)p.addPath(roundPoly(r,.06));return p})());
function star(x,cx,cy,r,rot=-Math.PI/2,n=5,q=.42){x.beginPath();for(let i=0;i<n*2;i++){const a=rot+i*Math.PI/n,R=i%2?r*q:r;x.lineTo(cx+Math.cos(a)*R,cy+Math.sin(a)*R)}x.closePath();x.fill()}
const M={ // simple flag-inspired markings, drawn in body units and clipped to the outline
  TX(x,b){const w=b[2]-b[0];x.fillStyle='#fff';x.fillRect(b[0],b[1],w,(b[3]-b[1])*.52);x.fillStyle='#1f3f94';x.fillRect(b[0],b[1],w*.36,b[3]-b[1]);x.fillStyle='#fff';star(x,b[0]+w*.24,b[1]+(b[3]-b[1])*.56,.1)},
  OH(x,b){x.fillStyle='#fff';for(let i=0;i<3;i++)x.fillRect(b[0],b[1]+(b[3]-b[1])*(.2+i*.3),b[2]-b[0],(b[3]-b[1])*.14)},
  CO(x,b){const h=b[3]-b[1];x.fillStyle='#fff';x.fillRect(b[0],b[1]+h*.34,b[2]-b[0],h*.32)},
  AZ(x,b){const cx=(b[0]+b[2])/2,cy=b[1]+(b[3]-b[1])*.55;x.fillStyle='#ffd34d';for(let i=0;i<7;i++){const a=Math.PI+(i*2+.5)*Math.PI/14;x.beginPath();x.moveTo(cx,cy);x.lineTo(cx+Math.cos(a)*2,cy+Math.sin(a)*2);x.lineTo(cx+Math.cos(a+Math.PI/14)*2,cy+Math.sin(a+Math.PI/14)*2);x.fill()}x.fillStyle='#24508f';x.fillRect(b[0],cy,3,2)},
  NM(x,b){},AL(x,b){x.strokeStyle='#c8102e';x.lineWidth=.17;x.beginPath();x.moveTo(b[0],b[1]);x.lineTo(b[2],b[3]);x.moveTo(b[2],b[1]);x.lineTo(b[0],b[3]);x.stroke()},
  FL(x,b){},MD(x,b){for(let i=0;i<14;i++){x.fillStyle=i%2?'#1d1633':'#e9b320';x.beginPath();x.moveTo(b[0]+i*.18,b[1]);x.lineTo(b[0]+i*.18+.18,b[1]);x.lineTo(b[0]+i*.18-.3,b[3]);x.lineTo(b[0]+i*.18-.48,b[3]);x.fill()}x.fillStyle='#c8102e';x.fillRect((b[0]+b[2])/2+.12,b[1],2,2)},
  AK(x,b){x.fillStyle='#ffc93c';for(const [u,v] of [[-.42,-.22],[-.3,-.3],[-.18,-.27],[-.05,-.33]])star(x,u,v,.05)},
  DC(x,b){const h=b[3]-b[1];x.fillStyle='#e4002b';x.fillRect(b[0],b[1]+h*.62,3,h*.09);x.fillRect(b[0],b[1]+h*.8,3,h*.09)},
  HI(x,b){},MO(x,b){const h=b[3]-b[1];x.fillStyle='#fff';x.fillRect(b[0],b[1]+h*.36,3,h*.28);x.fillStyle='#3a64b0';x.fillRect(b[0],b[1]+h*.64,3,h)},
  NC(x,b){x.fillStyle='#e0314b';x.fillRect(b[0]+(b[2]-b[0])*.55,b[1],3,(b[3]-b[1])*.5)},IA(x,b){x.fillStyle='#fff6d8';x.fillRect(b[0]+(b[2]-b[0])*.3,b[1],(b[2]-b[0])*.42,3)},
  MN(x,b){x.fillStyle='#143c6b';x.beginPath();x.moveTo(b[0],b[1]);x.lineTo(b[0]+.36,b[1]);x.lineTo(b[0]+.2,(b[1]+b[3])/2);x.lineTo(b[0]+.36,b[3]);x.lineTo(b[0],b[3]);x.fill()},
  UT(x,b){const h=b[3]-b[1];x.fillStyle='#fff2df';x.beginPath();x.moveTo(b[0],b[1]+h*.5);x.lineTo(b[0]+.25,b[1]+h*.34);x.lineTo(b[0]+.45,b[1]+h*.46);x.lineTo(b[0]+.7,b[1]+h*.3);x.lineTo(b[2],b[1]+h*.5);x.lineTo(b[2],b[1]+h*.68);x.lineTo(b[0],b[1]+h*.68);x.fill();x.fillStyle='#c0392b';x.fillRect(b[0],b[1]+h*.68,3,3)},
  WI(x,b){x.fillStyle='#e8a812';for(const [u,v,r] of [[-.3,-.22,.07],[.25,.3,.09],[-.18,.36,.06],[.36,-.05,.05]]){x.beginPath();x.arc(u,v,r,0,TAU);x.fill()}},
  GA(x,b){},SC(x,b){},RI(x,b){},CA(x,b){const h=b[3]-b[1];x.fillStyle='#d6284b';x.fillRect(b[0],b[1]+h*.8,3,3)}};
const HAT={ // small props that sit on the head; origin = top of the head, units = body units
  TX(x){x.fillStyle='#a9713b';x.strokeStyle=INK;x.lineWidth=.045;x.beginPath();x.ellipse(0,.02,.46,.1,0,0,TAU);x.fill();x.stroke();x.beginPath();x.moveTo(-.23,0);x.quadraticCurveTo(-.24,-.3,-.1,-.29);x.quadraticCurveTo(0,-.22,.1,-.29);x.quadraticCurveTo(.24,-.3,.23,0);x.closePath();x.fill();x.stroke();x.fillStyle='#5c3a1b';x.fillRect(-.215,-.08,.43,.06)},
  WI(x){x.fillStyle='#ffe27a';x.strokeStyle=INK;x.lineWidth=.04;x.beginPath();x.moveTo(-.34,.04);x.lineTo(.34,.04);x.lineTo(.34,-.08);x.lineTo(-.24,-.3);x.closePath();x.fill();x.stroke();x.fillStyle='#e8b83a';for(const [u,v,r] of [[-.1,-.08,.045],[.12,-.04,.035]]){x.beginPath();x.arc(u,v,r,0,TAU);x.fill()}},
  DC(x){x.fillStyle='#2a2550';x.strokeStyle=INK;x.lineWidth=.045;x.beginPath();x.ellipse(0,.02,.34,.075,0,0,TAU);x.fill();x.stroke();rr(x,-.2,-.36,.4,.36,.03);x.fill();x.stroke();x.fillStyle='#e4002b';x.fillRect(-.19,-.1,.38,.07)},
  RI(x){x.strokeStyle=INK;x.lineWidth=.05;x.fillStyle='#e4572e';x.beginPath();x.arc(0,.04,.26,Math.PI,0);x.closePath();x.fill();x.stroke();x.beginPath();x.moveTo(0,-.22);x.lineTo(0,-.34);x.stroke();x.fillStyle='#ffd23f';x.beginPath();x.ellipse(0,-.36,.24,.05,0,0,TAU);x.fill();x.stroke()},
  IA(x){x.strokeStyle=INK;x.lineWidth=.04;x.fillStyle='#3a9d4a';for(const s of [-1,1]){x.beginPath();x.moveTo(0,.06);x.quadraticCurveTo(s*.2,-.06,s*.16,-.24);x.quadraticCurveTo(s*.02,-.12,0,.06);x.fill();x.stroke()}x.fillStyle='#ffd23f';x.beginPath();x.ellipse(0,-.16,.085,.2,0,0,TAU);x.fill();x.stroke()},
  ME(x){x.strokeStyle=INK;x.lineWidth=.04;x.fillStyle='#e4572e';for(const s of [-1,1]){x.beginPath();x.moveTo(s*.05,.02);x.quadraticCurveTo(s*.3,-.05,s*.26,-.26);x.lineTo(s*.17,-.14);x.lineTo(s*.12,-.27);x.quadraticCurveTo(s*.02,-.1,s*.05,.02);x.fill();x.stroke()}},
  NY(x){x.strokeStyle=INK;x.lineWidth=.04;x.fillStyle='#ffcc00';x.beginPath();x.arc(0,.04,.28,Math.PI,0);x.closePath();x.fill();x.stroke();rr(x,-.36,.0,.72,.075,.03);x.fill();x.stroke();rr(x,-.05,-.27,.1,.28,.03);x.fill();x.stroke()},
  AK(x){x.strokeStyle=INK;x.lineWidth=.04;x.fillStyle='#8fd0ff';x.beginPath();x.arc(0,.05,.27,Math.PI,0);x.closePath();x.fill();x.stroke();x.fillStyle='#fff';rr(x,-.31,-.02,.62,.11,.05);x.fill();x.stroke();x.beginPath();x.arc(0,-.25,.075,0,TAU);x.fill();x.stroke()},
  HI(x){x.strokeStyle=INK;x.lineWidth=.03;x.fillStyle='#ff6fa3';for(let i=0;i<5;i++){const a=i*TAU/5;x.beginPath();x.arc(.12+Math.cos(a)*.085,-.02+Math.sin(a)*.085,.07,0,TAU);x.fill();x.stroke()}x.fillStyle='#ffd23f';x.beginPath();x.arc(.12,-.02,.05,0,TAU);x.fill();x.stroke()},
  UT(x){x.strokeStyle=INK;x.lineWidth=.035;x.fillStyle='#ffd23f';[[.24,0],[.21,-.09],[.16,-.18],[.09,-.26]].forEach(([w,y])=>{rr(x,-w,y-.05,w*2,.1,.05);x.fill();x.stroke()});x.fillStyle=INK;x.beginPath();x.arc(0,.02,.045,0,TAU);x.fill()},
  OH(x){x.strokeStyle=INK;x.lineWidth=.04;x.fillStyle='#1f3f94';x.beginPath();x.arc(0,.05,.25,Math.PI,0);x.closePath();x.fill();x.stroke();x.beginPath();x.ellipse(.24,.04,.17,.045,.06,0,TAU);x.fill();x.stroke();x.strokeStyle='#fff';x.lineWidth=.05;x.beginPath();x.arc(0,-.07,.07,0,TAU);x.stroke()},
  ID(x){x.strokeStyle=INK;x.lineWidth=.04;x.fillStyle='#d8a25a';x.beginPath();x.ellipse(0,-.1,.21,.14,-.25,0,TAU);x.fill();x.stroke();x.fillStyle='#7a4f1d';for(const [u,v] of [[-.08,-.1],[.05,-.14],[.09,-.03]]){x.beginPath();x.arc(u,v,.018,0,TAU);x.fill()}}};
HAT.FL=x=>{}; HAT.KY=x=>{x.strokeStyle=INK;x.lineWidth=.04;x.fillStyle='#c0392b';rr(x,-.18,-.2,.36,.24,.05);x.fill();x.stroke();x.fillStyle='#fff';x.fillRect(-.1,-.19,.05,.22);x.fillRect(.04,-.19,.05,.22)};
function face(x,k,o){ // eyes, lids, brows, mouth
  const [fx,fy,r0]=ST[k].face,r=clamp(r0*.52,.125,.215),gap=r*1.02,t=o.t||0,L=o.look||[0,0],mood=o.face||'neutral';
  const wide={shock:1.22,scared:1.14,happy:1}[mood]||1,ph=mood==='shock'?.34:mood==='scared'?.42:.56;
  x.save();x.translate(fx,fy-r*.35);x.lineWidth=.036;x.strokeStyle=INK;
  const glasses=k==='FL'||k==='CA';
  for(const s of [-1,1]){x.save();x.translate(s*gap,0);
    if(mood==='happy'&&!o.open){x.lineWidth=.055;x.lineCap='round';x.beginPath();x.arc(0,r*.35,r*.72,Math.PI*1.12,Math.PI*1.88);x.stroke();x.restore();continue}
    x.fillStyle='#fff';x.beginPath();x.ellipse(0,0,r*wide*.94,r*wide*1.08,0,0,TAU);x.fill();x.stroke();x.save();x.clip();
    x.fillStyle=INK;const px=L[0]*r*.42,py=L[1]*r*.45;x.beginPath();x.ellipse(px,py,r*ph,r*ph*1.12,0,0,TAU);x.fill();x.fillStyle='#fff';x.beginPath();x.arc(px-r*.17,py-r*.22,r*.15,0,TAU);x.fill();
    const lid=Math.max(o.blink||0,mood==='flat'?.45:mood==='smug'?.38:mood==='sad'?.2:0);if(lid>0){x.fillStyle=mix(C[k][0],INK,.22);x.fillRect(-r*1.6,-r*1.6,r*3.2,r*(1.6-1.15+2.3*lid));x.fillStyle=INK;x.fillRect(-r*1.6,-r*1.15+r*2.3*lid,r*3.2,.03)}x.restore();
    if(mood==='angry'||mood==='sad'||mood==='scared'||mood==='smug'){x.lineCap='round';x.lineWidth=.06;x.save();x.translate(0,-r*(mood==='smug'&&s>0?1.62:1.34));x.rotate(mood==='angry'?-s*-.4:mood==='smug'?(s>0?-.28:.1):s*-.4*-1);x.beginPath();x.moveTo(-r*.72,0);x.lineTo(r*.72,0);x.stroke();x.restore()}
    x.restore()}
  if(k==='FL'){x.save();x.translate(0,-r*1.75);x.rotate(-.08);x.fillStyle=INK;for(const s of [-1,1]){x.beginPath();x.ellipse(s*gap*.95,0,r*.8,r*.55,0,0,TAU);x.fill();x.fillStyle='#ff6fa3';x.beginPath();x.ellipse(s*gap*.95,0,r*.6,r*.36,0,0,TAU);x.fill();x.fillStyle=INK}x.fillRect(-gap*.4,-.02,gap*.8,.04);x.restore()}
  const m=o.mouth||0,my=r*1.62;x.lineWidth=.036;x.lineCap='round';x.strokeStyle=INK;
  if(m>.08){x.fillStyle='#7a1f35';x.beginPath();x.ellipse(0,my,r*(.5+.12*m),r*(.18+.5*m),0,0,TAU);x.fill();x.stroke();x.save();x.clip();x.fillStyle='#ff7d8f';x.beginPath();x.ellipse(0,my+r*(.2+.42*m),r*.42,r*.3,0,0,TAU);x.fill();x.restore()}
  else{x.beginPath();x.lineWidth=.045;if(mood==='happy')x.arc(0,my-r*.32,r*.5,.25,Math.PI-.25);else if(mood==='smug'){x.moveTo(-r*.34,my);x.quadraticCurveTo(r*.15,my+r*.24,r*.48,my-r*.2)}else if(mood==='sad'||mood==='scared')x.arc(0,my+r*.42,r*.42,Math.PI*1.2,Math.PI*1.8);else if(mood==='shock')x.ellipse(0,my+r*.05,r*.2,r*.28,0,0,TAU);else{x.moveTo(-r*.32,my);x.lineTo(r*.32,my)}
    if(mood==='shock'){x.fillStyle='#7a1f35';x.fill()}x.stroke()}
  if(o.sweat){x.fillStyle='#9fe3ff';x.lineWidth=.025;const y=((t*1.3)%1)*r*1.5;x.beginPath();x.ellipse(gap+r*1.25,-r*.6+y,r*.16,r*.24,0,0,TAU);x.fill();x.stroke()}
  x.restore()}
const LEG=.17;
function groundY(k){return Math.max(ST[k].feet[0][1],ST[k].feet[1][1],k==='HI'?-9:ST[k].box[3]*.97)+LEG}
const midX=k=>(ST[k].feet[0][0]+ST[k].feet[1][0])/2;
function state(x,k,o){ // o: x,y = where the feet stand; size = px per body unit (before the state's own size)
  const s=(o.size||200)*(o.raw?1:BODY(k)),S=ST[k],g=groundY(k),t=o.t||0,w=o.walk;let sy=o.sy||1,sx=o.sx||1;
  const bob=w!=null?Math.abs(Math.sin(w*Math.PI))*.05:Math.sin(t*2.2+(o.seed||0))*.008;
  if(w==null&&o.idle!==false){sy*=1+Math.sin(t*2.2+(o.seed||0))*.012;sx*=1-Math.sin(t*2.2+(o.seed||0))*.008}
  x.save();if(o.alpha!=null)x.globalAlpha=o.alpha;x.translate(o.x,o.y);if(o.pivot){x.translate(0,-o.pivot*s);x.rotate(o.rot||0);x.translate(0,o.pivot*s)}else x.rotate(o.rot||0);x.scale(s*sx,s*sy);x.translate(-midX(k),-g-bob);
  x.lineJoin='round';x.lineCap='round';
  if(!o.noLegs)S.feet.forEach(([a,b],i)=>{const lift=w!=null?Math.max(0,Math.sin((w+i)*Math.PI))*.1:o.kick?Math.max(0,Math.sin(t*16+i*Math.PI))*.12:0,dx=w!=null?Math.cos((w+i)*Math.PI)*.09:o.kick?Math.cos(t*16+i*Math.PI)*.1:0,gy=g+bob-lift;x.strokeStyle=INK;x.lineWidth=.06;x.beginPath();x.moveTo(a,b-.04);x.lineTo(a+dx*.6,gy-.03);x.stroke();x.fillStyle=INK;x.beginPath();x.ellipse(a+dx+.025*(o.dir||1),gy-.035,.085,.045,0,0,TAU);x.fill()});
  const P=bodyPath(k),c=o.burnt?mix(C[k][0],'#2b2233',.62*o.burnt):C[k][0];
  x.strokeStyle=INK;x.lineWidth=.088;x.stroke(P);x.fillStyle=c;x.fill(P);
  x.save();x.clip(P);if(M[k])M[k](x,S.box);if(o.burnt){x.fillStyle=`rgba(43,34,51,${.6*o.burnt})`;x.fillRect(-3,-3,6,6)}
  x.fillStyle='rgba(29,22,51,.2)';const q=new Path2D();q.rect(-4,-4,8,8);const m2={a:1,b:0,c:0,d:1,e:-.045,f:-.06};q.addPath(P,m2);x.fill(q,'evenodd');
  x.fillStyle='rgba(255,255,255,.26)';const q2=new Path2D();q2.rect(-4,-4,8,8);q2.addPath(P,{a:1,b:0,c:0,d:1,e:.035,f:.045});x.fill(q2,'evenodd');x.restore();
  if(HAT[k]&&!o.noHat){x.save();const top=headTop(k);x.translate(top[0],top[1]-(o.hatUp||0));x.rotate(o.hatRot||0);const hs=k==='DC'?1.15:k==='RI'?1.2:.95;x.scale(hs,hs);HAT[k](x);x.restore()}
  if(o.hands){x.fillStyle=mix(c,'#ffffff',.25);x.strokeStyle=INK;x.lineWidth=.04;for(const h of o.hands){x.beginPath();x.arc(S.face[0]+h[0],S.face[1]+h[1],.085,0,TAU);x.fill();x.stroke()}}
  if(o.clip){clip(x,S)}
  face(x,k,o);x.restore()}
const ht={};function headTop(k){return ht[k]||(ht[k]=(()=>{const [fx,fy]=ST[k].face;let m=9;for(const dx of [-.12,-.06,0,.06,.12]){for(const r of ST[k].rings)for(let i=0;i<r.length;i++){const [a,b]=r[i],[u,v]=r[(i+1)%r.length],X=fx+dx;if((a-X)*(u-X)<=0&&a!==u)m=Math.min(m,b+(v-b)*(X-a)/(u-a))}}return[fx,m+.02]})())}
function clip(x,S){x.save();x.translate(S.face[0]+.52,S.face[1]+.2);x.rotate(.12);x.fillStyle='#b07a43';x.strokeStyle=INK;x.lineWidth=.035;rr(x,-.17,-.24,.34,.46,.04);x.fill();x.stroke();x.fillStyle='#fffdf3';rr(x,-.13,-.18,.26,.36,.02);x.fill();x.fillStyle='#9aa4b8';for(let i=0;i<4;i++)x.fillRect(-.1,-.13+i*.075,.2-(i%2)*.06,.022);x.fillStyle='#d6d9e4';rr(x,-.06,-.28,.12,.08,.02);x.fill();x.stroke();x.restore()}

/* ---------- letters that make the bridge ---------- */
const lc=new Map(),CELL=1,LH=1.16; // one letter = one cell wide
function letterPath(ch){let p=lc.get(ch);if(p)return p;p=new Path2D();if(ch==='I'){p.roundRect(.13,-LH,.74,.3,.06);p.roundRect(.32,-LH+.16,.36,LH-.32,.02);p.roundRect(.13,-.3,.74,.3,.06)}else{const g=glyph('big',ch),b=g.b,w=b.x2-b.x1,h=b.y2-b.y1;p.addPath(g.p,{a:.9/w,b:0,c:0,d:LH/h,e:.05-b.x1*.9/w,f:-b.y2*LH/h})}lc.set(ch,p);return p}
function letter(x,ch,k,o){ // o: x,y = bottom-left corner of the cell; u = px per letter
  const u=o.u||130,col=o.col||C[k][0],p=letterPath(ch);x.save();x.translate(o.x+u/2,o.y-u*LH/2);x.rotate(o.rot||0);x.scale(u*(o.s==null?1:o.s)*(o.sx||1),u*(o.s==null?1:o.s)*(o.sy||1));x.translate(-.5,LH/2);x.lineJoin='round';
  x.save();x.translate(.05,.07);x.strokeStyle=INK;x.lineWidth=.12;x.stroke(p);x.fillStyle=mix(col,INK,.45);x.fill(p);x.restore();
  x.strokeStyle=INK;x.lineWidth=.12;x.stroke(p);x.fillStyle=o.hot?mix(col,'#ff5a1f',o.hot):col;x.fill(p);x.save();x.clip(p);x.fillStyle='rgba(255,255,255,.34)';x.fillRect(-1,-LH-1,3,1.17);x.fillStyle='rgba(29,22,51,.13)';x.fillRect(-1,-.2,3,1);x.restore();x.restore()}
module.exports={createCanvas,Path2D,FONT,ST,C,INK,TAU,BODY,lerp,clamp,mix,lum,rng,text,width,wrap,rr,star,state,groundY,midX,headTop,letter,LH,roundPoly,glyph};
