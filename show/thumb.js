// node thumb.js out.png  -> 1280x720 thumbnail for episode 1
const L=require('./lib/show.js'),{D,INK,TAU,text,state,letter,rr}=L,fs=require('fs');const W=1280,H=720,c=D.createCanvas(W,H),x=c.getContext('2d');
L.sky(x,W,H,1.2,300);const GY=405,g0=132,u=122,gap=5.6*u,LV=L.LAVA,up=-215;x.save();x.translate(g0,GY);
const gl=x.createLinearGradient(0,-120,0,260);gl.addColorStop(0,'rgba(255,140,40,0)');gl.addColorStop(1,'rgba(255,150,40,.85)');x.fillStyle=gl;x.fillRect(-g0,-120,W,440);
const lav=f=>{x.save();x.translate(0,up);L.lava(x,-g0-20,W,2.2,f);x.restore()};lav(false);L.cliff(x,gap,1,-g0,W,4);L.cliff(x,0,-1,-g0-60,W,9);
[...'TEXAS'].forEach((ch,i)=>letter(x,ch,'TX',{x:i*u,y:L.LH*u,u}));
x.setLineDash([16,10]);x.strokeStyle='#ff1f44';x.lineWidth=10;rr(x,5*u+9,8,gap-5*u-13,L.LH*u-14,10);x.stroke();x.setLineDash([]);
state(x,'TX',{x:5*u-48,y:5,size:163,t:.4,face:'scared',look:[.55,.95],sweat:true,mouth:.95});
state(x,'RI',{x:gap+215,y:4,size:290,t:.2,face:'happy',mouth:.7,open:false});lav(true);x.restore();
// tick and cross
const badge=(X,Y,r,ok)=>{x.fillStyle=INK;x.beginPath();x.arc(X,Y,r+8,0,TAU);x.fill();x.fillStyle=ok?'#22c55e':'#ff2e4d';x.beginPath();x.arc(X,Y,r,0,TAU);x.fill();x.strokeStyle='#fff';x.lineWidth=r*.3;x.lineCap='round';x.lineJoin='round';x.beginPath();if(ok){x.moveTo(X-r*.42,Y+r*.05);x.lineTo(X-r*.1,Y+r*.38);x.lineTo(X+r*.46,Y-r*.34)}else{x.moveTo(X-r*.36,Y-r*.36);x.lineTo(X+r*.36,Y+r*.36);x.moveTo(X+r*.36,Y-r*.36);x.lineTo(X-r*.36,Y+r*.36)}x.stroke()};
badge(1172,120,54,true);
text(x,'TOO',40,168,150,{f:'big',fill:'#ffe13d',stroke:INK,sw:14,shadow:[0,10,INK]});text(x,'SHORT?!',40,312,110,{f:'big',fill:'#fff',stroke:INK,sw:13,shadow:[0,9,INK]});
fs.writeFileSync(process.argv[2],c.toBuffer('image/png'));
