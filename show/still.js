// node still.js <episode.js> out.png t1 t2 ...  -> a contact sheet of frames
const [,,ep,out,...T]=process.argv,fs=require('fs'),{createCanvas}=require('@napi-rs/canvas'),e=require(require('path').resolve(ep));const n=T.length,cols=n>4?3:n>1?2:1,w=n>1?640:1600,h=w*9/16,s=createCanvas(cols*w,Math.ceil(n/cols)*h),q=s.getContext('2d'),c=createCanvas(e.W,e.H),x=c.getContext('2d');
console.log('length',e.END.toFixed(1),'s');T.forEach((t,i)=>{e.draw(x,+t);q.drawImage(c,(i%cols)*w,Math.floor(i/cols)*h,w,h)});fs.writeFileSync(out,s.toBuffer('image/png'));
