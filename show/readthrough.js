// node readthrough.js plan.json part of out.mp4  -> one share of the listening video (readthrough.py calls this)
const L=require('./lib/show.js'),F=require('./lib/field.js'),{D,INK,TAU,text,width,wrap,rr,state,ST,clamp,groundY,headTop,rng}=L,fs=require('fs'),{spawn}=require('child_process');
const P=JSON.parse(fs.readFileSync(process.argv[2])),part=+process.argv[3],of=+process.argv[4],W=1920,H=1080,w=1280,h=720,FPS=P.fps,LAST=Math.ceil(P.end*FPS);
const bg={};for(const n of ['field','lava']){const c=D.createCanvas(w,h),x=c.getContext('2d');x.scale(w/W,h/H);if(n==='field')F.field(x,W,H,1,300,700);else{L.sky(x,W,H,2,300);x.save();x.translate(W/2,H/2);x.scale(1.05,1.05);x.translate(-600,-90);L.lava(x,-600,1800,1.2,false);L.lava(x,-600,1800,1.2,true);x.restore();x.fillStyle='#6a4a4f';x.strokeStyle=INK;x.lineWidth=10;x.beginPath();x.moveTo(430,H+20);x.lineTo(520,905);x.lineTo(1400,905);x.lineTo(1490,H+20);x.closePath();x.fill();x.stroke();x.fillStyle='#5fc25a';rr(x,505,890,910,34,14);x.fill();x.stroke()}bg[n]=c}
const size=(k,hh,ww)=>{const b=ST[k].box;return Math.min(hh/(groundY(k)-headTop(k)[1]+(k==='AK'||k==='DC'?.5:.36)),ww/(b[2]-b[0]))},one=(x,k,X,Y,hh,ww,t,o)=>state(x,k,{x:X,y:Y,raw:true,size:size(k,hh,ww),t,open:true,blink:((t*.31+rng(k.charCodeAt(0)*31+k.charCodeAt(1))())%1)>.965?1:0,...o});
const CROWD=['OH','NY','GA','TX','MN','CA','WA','LA','CO','FL','ME'];
function draw(x,t){x.setTransform(1,0,0,1,0,0);let now=null,note=null;for(const i of P.items){if(i.a>t)break;if(i.s&&i.k)now=i;if(i.note)note=t<i.b?i:null}
  x.drawImage(bg[(now||P.items[0]).bg||'field'],0,0);x.scale(w/W,h/H);if(!now)now=P.items.find(i=>i.k);
  const on=t>=now.a&&t<now.b,m=on?clamp((now.env[Math.floor((t-now.a)*FPS)]||0)*1.35):0;
  if(now.k==='ALL')CROWD.map((k,i)=>[k,i]).sort((a,b)=>(a[1]%2)-(b[1]%2)).forEach(([k,i])=>one(x,k,190+i*154,(i%2?930:800),i%2?330:290,300,t+i,{face:now.face,mouth:clamp(m*(.75+.4*Math.sin(i*2.1+t*9)))}));
  else one(x,now.k,W/2,935,575,760,t,{face:now.face,mouth:m,look:[Math.sin(t*.7)*.25,.05],clip:now.k==='DC'});
  // who is it
  const n=now.name,nw=width(n,54,'big')+72;x.fillStyle=INK;rr(x,W/2-nw/2,952,nw,92,28);x.fill();x.fillStyle='#ffd23f';rr(x,W/2-nw/2+6,958,nw-12,80,24);x.fill();text(x,n,W/2,1016,54,{f:'big',align:'center',fill:INK});
  if(on)L.bubble(x,{s:now.s,a:now.a,b:now.b,talk:now.a+Math.max(.1,(now.b-now.a)*.75),syl:[],big:true,side:0},W/2+(now.k==='ALL'?0:40),now.k==='ALL'?470:335,t,W,H);
  if(now.scene||P.title){const s=now.scene||P.title,sw=width(s,40,'big')+56;x.fillStyle='rgba(29,22,51,.82)';rr(x,40,36,sw,70,20);x.fill();text(x,s,68,86,40,{f:'big',fill:'#fff'})}
  if(note){const l=wrap(note.note,38,1240),hh=l.length*46+36;x.fillStyle='rgba(29,22,51,.82)';rr(x,W/2-660,170-0,1320,hh,20);x.fill();l.forEach((s,i)=>text(x,s,W/2,170+50+i*46,38,{align:'center',fill:'#fff6df'}))}}
(async()=>{const c=D.createCanvas(w,h),x=c.getContext('2d'),a=Math.floor(LAST*part/of),b=Math.floor(LAST*(part+1)/of);
  if(process.argv[5].endsWith('.png')){const n=of,s=D.createCanvas(w/2*4,h/2*Math.ceil(n/4)),y=s.getContext('2d');for(let i=0;i<n;i++){draw(x,P.at?P.at[i]:P.end*(i+.5)/n);y.drawImage(c,(i%4)*w/2,Math.floor(i/4)*h/2,w/2,h/2)}return fs.writeFileSync(process.argv[5],s.toBuffer('image/png'))}
  const ff=spawn('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',`${w}x${h}`,'-r',FPS,'-i','-','-c:v','libx264','-preset','veryfast','-crf','23','-pix_fmt','yuv420p',process.argv[5]],{stdio:['pipe','inherit','inherit']});
  for(let f=a;f<b;f++){draw(x,f/FPS);if(!ff.stdin.write(Buffer.from(c.data())))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r))})();
