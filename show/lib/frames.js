// draws one slice of an episode and pipes raw frames to ffmpeg; or writes the list of sounds
const [,,ep,mode,...a]=process.argv,path=require('path'),fs=require('fs'),{spawn}=require('child_process'),{createCanvas}=require('@napi-rs/canvas'),e=require(path.resolve(ep));
if(mode==='events'){fs.writeFileSync(a[0],JSON.stringify({end:e.END,events:e.S.audio,quiet:e.QUIET||[],score:!!e.SCORE}));process.exit()}
(async()=>{const [i,n,out]=[+a[0],+a[1],a[2]],N=Math.floor(e.END*e.FPS),f0=Math.floor(N*i/n),f1=Math.floor(N*(i+1)/n),Z=+(process.env.SCALE||1),w=Math.round(e.W*Z/2)*2,h=Math.round(e.H*Z/2)*2,c=createCanvas(w,h),x=c.getContext('2d');
const ff=spawn('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',`${w}x${h}`,'-r',e.FPS,'-i','-','-c:v','libx264','-preset',process.env.PRESET||'veryfast','-crf',process.env.CRF||'18','-pix_fmt','yuv420p','-threads','1',out],{stdio:['pipe','inherit','inherit']});
for(let f=f0;f<f1;f++){x.setTransform(1,0,0,1,0,0);e.draw(x,f/e.FPS);const b=Buffer.from(c.data());if(!ff.stdin.write(b))await new Promise(r=>ff.stdin.once('drain',r))}ff.stdin.end();await new Promise(r=>ff.on('close',r))})();
