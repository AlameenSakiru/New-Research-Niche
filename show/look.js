// node look.js <folder>  -> three style pictures for video 1
const L=require('./lib/show.js'),F=require('./lib/field.js'),{D,U,INK,TAU,text,rr,state,letter,mix,ST,BODY}=L,fs=require('fs'),path=require('path'),out=process.argv[2],W=1920,H=1080;
const mk=()=>{const c=D.createCanvas(W,H);return[c,c.getContext('2d')]},save=(c,n)=>fs.writeFileSync(path.join(out,n),c.toBuffer('image/png'));
const say=(x,s,px,py,side=0)=>L.bubble(x,{s,a:0,b:99,talk:.5,syl:[],big:false,side},px,py,2,W,H);
const st=(x,k,X,Y,size,o={})=>state(x,k,{x:X,y:Y,size,t:o.t||0,idle:false,...o});
/* 1. the picking */
{const [c,x]=mk(),g=610;F.field(x,W,H,1,200,g);x.save();
 const back=['CO','MT','NM','KS','SD','MN','MO','IL','AL','MS','KY','NC','VA','WV','OK','NE'],mid=['OH','NY','GA','AZ','WI','MI','ID','OR','WA','IA','LA'];
 back.forEach((k,i)=>st(x,k,70+i*120,690+(i%2)*10,92,{face:['neutral','happy','flat','smug'][i%4],look:[(960-(70+i*120))/1400,.3]}));mid.forEach((k,i)=>{if(i===5)return;st(x,k,120+i*170,800+(i%2)*12,112,{face:['happy','angry','neutral','smug','happy','','flat','neutral','happy','shock','happy'][i],look:[(960-(120+i*170))/1400,.35]})});
 x.restore();x.save();x.translate(1610,760);x.scale(1.15,1.15);L.chair(x,0);x.restore();st(x,'DC',1612,560,190,{face:'flat',look:[-.7,.5],clip:true,noLegs:true});F.whistle(x,1560,520,44);
 st(x,'TX',330,985,205,{face:'smug',look:[.7,.1]});st(x,'CA',1420,985,205,{face:'smug',look:[-.8,.1]});F.cone(x,985,962,352);
 st(x,'RI',765,964,262,{face:'scared',look:[.8,-.35]});say(x,'...The cone?',757,668);save(c,'look 1 - the picking.png')}
/* 2. the bench */
{const [c,x]=mk(),g=560;F.field(x,W,H,2,900,g);F.bench(x,980,880,1500);st(x,'TX',330,690,82,{face:'happy'});st(x,'OH',470,694,82,{face:'happy'});F.cone(x,590,700,96);st(x,'CA',720,690,82,{face:'happy'});st(x,'FL',850,694,82,{face:'happy'});text(x,'CONE!  CONE!  CONE!',590,520,46,{f:'big',align:'center',fill:'#fff',stroke:INK,sw:8});
 F.shirt(x,1010,812,250,{len:3.5});const s=390;st(x,'RI',960,806+.17*s*.5,s,{face:'sad',look:[-.5,-.2]});F.book(x,840,730,170,{rot:-.1});F.hand(x,760,748,17,'RI');F.hand(x,918,742,17,'RI');
 say(x,"It's the only big thing I have.",985,436);save(c,'look 2 - the bench.png')}
/* 3. the bridge */
{const [c,x]=mk(),z=.82,cx=6*U+60,cy=60;L.sky(x,W,H,1.4,300);const X0=cx-W/2/z,X1=cx+W/2/z,gap=12*U+6;x.save();x.translate(W/2,H/2);x.scale(z,z);x.translate(-cx,-cy);const gl=x.createLinearGradient(0,-160,0,L.LAVA);gl.addColorStop(0,'rgba(255,140,40,0)');gl.addColorStop(1,'rgba(255,150,40,.7)');x.fillStyle=gl;x.fillRect(X0,-160,X1-X0,L.LAVA+160);L.lava(x,X0,X1,2.2,false);
 // the melting rock on the left, the green safe side on the right
 L.cliff(x,gap,1,X0,X1,4);x.fillStyle='#5fc25a';x.fillRect(gap+6,-10,X1-gap,30);x.strokeStyle=INK;x.lineWidth=9;x.beginPath();x.moveTo(gap,-10);x.lineTo(X1,-10);x.stroke();F.sign(x,gap+262,-8,1,'SAFE','SIDE');
 x.save();x.beginPath();x.rect(X0-40,-600,400-X0,1600);x.clip();L.cliff(x,0,-1,X0,X1,9);x.restore();x.fillStyle='#5fc25a';x.fillRect(X0,-10,-X0-6,30);x.strokeStyle=INK;x.lineWidth=9;x.beginPath();x.moveTo(X0,-10);x.lineTo(0,-10);x.stroke();
 [...'RHODE ISLAND'].forEach((ch,i)=>{if(ch!==' ')letter(x,ch,'RI',{x:i*U,y:L.LH*U,u:U,col:'#f3dca6'})});
 const glow=x.createRadialGradient(5.5*U,70,20,5.5*U,70,230);glow.addColorStop(0,'rgba(255,240,150,.95)');glow.addColorStop(1,'rgba(255,240,150,0)');x.fillStyle=glow;x.beginPath();x.arc(5.5*U,70,230,0,TAU);x.fill();F.cone(x,5.5*U,L.LH*U,L.LH*U*1.06);
 for(const [k,X,Y,f] of [['OK',-250,-14,'happy'],['AK',-120,-14,'shock'],['NY',165,0,'happy'],['WY',330,0,'flat'],['FL',505,-70,'happy'],['HI',900,0,'happy'],['ID',1040,0,'happy'],['OH',1180,0,'happy'],['MA',1335,0,'happy']])st(x,k,X,Y,k==='AK'?120:112,{face:f,walk:.35,look:[.8,.1]});
 st(x,'RI',gap+48,-12,190,{face:'scared',look:[-.8,.4],sweat:true});F.arm(x,gap+22,-96,11.75*U,18,13,'RI');L.embers(x,X0,X1,3.1);L.lava(x,X0,X1,2.2,true);x.restore();say(x,"I've... got you... big guy.",(gap+48-cx)*z+W/2,336,-210);save(c,'look 3 - the bridge.png')}
