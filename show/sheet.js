// node sheet.js episode.js out.png from to [count] [columns]  -> pictures from a stretch of the episode, with the time on each
const [,,ep,out,a,b,n=20,cols=5]=process.argv,path=require('path'),fs=require('fs'),{createCanvas}=require('@napi-rs/canvas'),e=require(path.resolve(ep)),D=require('./lib/draw.js'),w=Math.round(1920/+cols),h=Math.round(w*9/16);
const c=createCanvas(e.W,e.H),x=c.getContext('2d'),s=createCanvas(w*cols,h*Math.ceil(n/cols)),y=s.getContext('2d'),end=Math.min(+b,e.END-.02);
for(let i=0;i<n;i++){const t=+a+(end-a)*(+n>1?i/(n-1):0);e.draw(x,t);y.drawImage(c,(i%cols)*w,Math.floor(i/cols)*h,w,h);D.text(y,t.toFixed(1),(i%cols)*w+8,Math.floor(i/cols)*h+h-10,22,{f:'big',fill:'#fff',stroke:'#1d1633',sw:4})}
fs.writeFileSync(out,s.toBuffer('image/png'));console.log(JSON.stringify(e.MARK||{}),'end',e.END.toFixed(1));
