// node captions.js episode.js folder  -> captions.srt (who says what, with real timing) and chapters.txt
const e=require(require('path').resolve(process.argv[2])),fs=require('fs'),out=process.argv[3],D=require('./lib/draw.js'),p=(n,l=2)=>String(Math.floor(n)).padStart(l,'0'),ts=t=>`${p(t/3600)}:${p(t/60%60)}:${p(t%60)},${p(t*1000%1000,3)}`;
const L=e.S.lines,who=k=>k==='ALL'?'EVERYONE':k==='DC'?'D.C.':D.ST[k].name.toUpperCase();
fs.writeFileSync(out+'/captions.srt',L.map((l,i)=>{const n=L[i+1],b=Math.min(Math.max(l.b+.25,l.a+1.1),n?Math.max(l.a+.4,n.a-.04):1e9);return `${i+1}\n${ts(l.a)} --> ${ts(b)}\n${who(l.who)}: ${l.s}\n`}).join('\n'));
const names=e.CHAPTERS||{};let last=-99;const rows=[];for(const [k,t] of Object.entries(e.MARK).sort((a,b)=>a[1]-b[1])){if(!names[k])continue;const s=rows.length?Math.round(t):0;if(s-last<10)continue;last=s;rows.push(`${Math.floor(s/60)}:${p(s%60)} ${names[k]}`)}
fs.writeFileSync(out+'/chapters.txt',rows.join('\n')+'\n');console.log(L.length+' captions\n'+rows.join('\n'));
