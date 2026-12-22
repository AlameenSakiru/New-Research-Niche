// node brand.js <folder>  -> channel art: profile picture, banner, video watermark
const L=require('./lib/show.js'),{D,INK,TAU,text,width,state,rr,mix}=L,fs=require('fs'),path=require('path'),out=process.argv[2];
const save=(c,n)=>fs.writeFileSync(path.join(out,n),c.toBuffer('image/png'));
function rays(x,W,H,cx,cy,a,b){const g=x.createRadialGradient(cx,cy,20,cx,cy,Math.max(W,H)*.72);g.addColorStop(0,a);g.addColorStop(1,b);x.fillStyle=g;x.fillRect(0,0,W,H);x.save();x.translate(cx,cy);x.rotate(.13);x.fillStyle='rgba(255,236,150,.3)';for(let i=0;i<12;i++){x.rotate(TAU/12);x.beginPath();x.moveTo(0,0);x.lineTo(-W*.09,-W);x.lineTo(W*.09,-W);x.fill()}x.restore()}
function cone(x,X,Y,h){x.save();x.translate(X,Y);x.scale(h,h);x.lineJoin='round';x.strokeStyle=INK;x.lineWidth=.06;x.fillStyle='#ff6a1a';x.beginPath();x.roundRect(-.38,-.13,.76,.13,.04);x.stroke();x.fill();const p=()=>{x.beginPath();x.moveTo(-.27,-.13);x.lineTo(-.075,-.95);x.quadraticCurveTo(0,-1.01,.075,-.95);x.lineTo(.27,-.13);x.closePath()};p();x.stroke();x.fill();x.save();p();x.clip();x.fillStyle='#fff';x.fillRect(-1,-.46,2,.17);x.fillRect(-1,-.78,2,.13);x.fillStyle='rgba(29,22,51,.16)';x.fillRect(.07,-1.1,1,2);x.restore();x.restore()}
function face(S,transparent){const c=D.createCanvas(S,S),x=c.getContext('2d');if(transparent){x.beginPath();x.arc(S/2,S/2,S/2-S*.01,0,TAU);x.clip()}rays(x,S,S,S/2,S*.46,'#ffc24a','#ef4a1e');
  x.fillStyle='#ffd23f';x.beginPath();x.moveTo(0,S);for(let i=0;i<=40;i++)x.lineTo(S*i/40,S*.835+Math.sin(i*.55)*S*.014);x.lineTo(S,S);x.fill();x.fillStyle='#ff5312';x.beginPath();x.moveTo(0,S);for(let i=0;i<=40;i++)x.lineTo(S*i/40,S*.872+Math.sin(i*.55+1.2)*S*.014);x.lineTo(S,S);x.fill();
  state(x,'TX',{x:S*.57,y:S*.905,size:S*.352,t:0,idle:false,face:'scared',look:[0,.25],mouth:.9,sweat:true});x.fillStyle='#ff5312';x.beginPath();x.moveTo(0,S);for(let i=0;i<=40;i++)x.lineTo(S*i/40,S*.895+Math.sin(i*.55+2.4)*S*.012);x.lineTo(S,S);x.fill();
  if(transparent){x.strokeStyle=INK;x.lineWidth=S*.045;x.beginPath();x.arc(S/2,S/2,S/2-S*.025,0,TAU);x.stroke()}return c}
save(face(800),'profile picture.png');save(face(300,true),'video watermark.png');
/* banner: phones show only the middle 1546x423, computers the middle strip, TVs everything */
const W=2560,H=1440,c=D.createCanvas(W,H),x=c.getContext('2d'),GY=905;
L.sky(x,W,H,2,900);x.save();x.translate(0,GY);const gl=x.createLinearGradient(0,-500,0,330);gl.addColorStop(0,'rgba(255,140,40,0)');gl.addColorStop(1,'rgba(255,150,40,.55)');x.fillStyle=gl;x.fillRect(0,-500,W,900);
x.save();x.translate(0,-60);L.lava(x,-20,W+20,1.4,false);x.restore();L.cliff(x,2440,-1,-40,W,9);
x.save();x.translate(0,-60);L.lava(x,-20,W+20,1.4,true);x.restore();
const SZ={TX:112,CA:112,FL:112,MI:100,NY:112,WY:104,GA:112,LA:108,ID:108,ME:112,WI:112,IA:112,OH:116,HI:118};
const F={TX:'smug',OH:'happy',FL:'happy',NY:'angry',HI:'happy',WY:'flat',MI:'neutral',CA:'smug',IA:'shock',WI:'happy',ID:'flat',ME:'smug',LA:'happy',GA:'neutral'};
const place=(k,X)=>state(x,k,{x:X,y:0,size:SZ[k],t:0,idle:false,face:F[k]||'neutral',look:[X<W/2?.45:-.45,0]});
place('MI',95);place('WY',235);place('NY',405);place('OH',556);place('TX',742);place('CA',1998);place('WI',2130);place('IA',2246);place('ID',2358);
state(x,'RI',{x:1766,y:0,size:132,t:0,idle:false,face:'happy',look:[.6,.1]});cone(x,1856,0,138);x.restore();
const T=(s,y,z,o={})=>text(x,s,W/2,y,z,{f:'big',align:'center',stroke:INK,sw:z*.1,shadow:[0,z*.085,INK],fill:'#fff',...o});
T('UNITED',664,150);T('MISTAKES',806,150,{fill:'#ffe13d'});text(x,'50 states. Zero good ideas.',W/2,870,50,{align:'center',fill:'#fff',stroke:INK,sw:8});
save(c,'banner.png');
module.exports={cone};
