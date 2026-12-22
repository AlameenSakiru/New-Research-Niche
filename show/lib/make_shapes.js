// One-off tool (needs: npm i topojson-client us-atlas). Turns US Census state outlines into small, smooth cartoon bodies (north up), with a face spot and foot spots
const tj=require('topojson-client'), t=require('us-atlas/states-10m.json'), fs=require('fs');
const AB={Alabama:'AL',Alaska:'AK',Arizona:'AZ',Arkansas:'AR',California:'CA',Colorado:'CO',Connecticut:'CT',Delaware:'DE','District of Columbia':'DC',Florida:'FL',Georgia:'GA',Hawaii:'HI',Idaho:'ID',Illinois:'IL',Indiana:'IN',Iowa:'IA',Kansas:'KS',Kentucky:'KY',Louisiana:'LA',Maine:'ME',Maryland:'MD',Massachusetts:'MA',Michigan:'MI',Minnesota:'MN',Mississippi:'MS',Missouri:'MO',Montana:'MT',Nebraska:'NE',Nevada:'NV','New Hampshire':'NH','New Jersey':'NJ','New Mexico':'NM','New York':'NY','North Carolina':'NC','North Dakota':'ND',Ohio:'OH',Oklahoma:'OK',Oregon:'OR',Pennsylvania:'PA','Rhode Island':'RI','South Carolina':'SC','South Dakota':'SD',Tennessee:'TN',Texas:'TX',Utah:'UT',Vermont:'VT',Virginia:'VA',Washington:'WA','West Virginia':'WV',Wisconsin:'WI',Wyoming:'WY'};
const area=r=>{let a=0;for(let i=0;i<r.length;i++){const [x,y]=r[i],[u,v]=r[(i+1)%r.length];a+=x*v-u*y}return Math.abs(a/2)};
function dp(p,e){ if(p.length<3) return p; let m=0,k=0;const [a,b]=[p[0],p[p.length-1]],L=Math.hypot(b[0]-a[0],b[1]-a[1])||1e-9;
  for(let i=1;i<p.length-1;i++){const d=L<1e-8?Math.hypot(p[i][0]-a[0],p[i][1]-a[1]):Math.abs((b[0]-a[0])*(a[1]-p[i][1])-(a[0]-p[i][0])*(b[1]-a[1]))/L; if(d>m){m=d;k=i}}
  return m>e?dp(p.slice(0,k+1),e).slice(0,-1).concat(dp(p.slice(k),e)):[a,b]}
const ring=(r,e)=>{const h=r.length>>1; return dp(r.slice(0,h+1),e).slice(0,-1).concat(dp(r.slice(h).concat([r[0]]),e)).slice(0,-1)};
const inside=(x,y,r)=>{let c=false;for(let i=0,j=r.length-1;i<r.length;j=i++){const [a,b]=r[i],[u,v]=r[j];if((b>y)!==(v>y)&&x<(u-a)*(y-b)/(v-b)+a)c=!c}return c};
const dist=(x,y,r)=>{let m=1e9;for(let i=0;i<r.length;i++){const [a,b]=r[i],[u,v]=r[(i+1)%r.length],k=Math.max(0,Math.min(1,((x-a)*(u-a)+(y-b)*(v-b))/((u-a)**2+(v-b)**2||1)));m=Math.min(m,Math.hypot(x-a-k*(u-a),y-b-k*(v-b)))}return m};
const out={};
for(const f of tj.feature(t,t.objects.states).features){ const n=f.properties.name, k=AB[n]; if(!k) continue;
  let P=(f.geometry.type==='Polygon'?[f.geometry.coordinates]:f.geometry.coordinates).map(p=>p[0].map(([a,b])=>[a>0?a-360:a,b]));
  let la=P.flat().map(q=>q[1]); const l0=(Math.min(...la)+Math.max(...la))/2, c=Math.cos(l0*Math.PI/180); P=P.map(r=>r.map(([a,b])=>[a*c,-b]));
  P.sort((a,b)=>area(b)-area(a)); const A0=area(P[0]); P=P.filter((r,i)=>i===0||area(r)>A0*(k==='HI'?.012:k==='MI'?.2:k==='AK'?.006:.05)); if(k==='HI')P=P.slice(0,8); if(k==='AK')P=P.slice(0,4);
  const s=1/Math.sqrt(P.reduce((a,r)=>a+area(r),0)); const all=P.flat(), xs=all.map(q=>q[0]),ys=all.map(q=>q[1]), cx=(Math.min(...xs)+Math.max(...xs))/2, cy=(Math.min(...ys)+Math.max(...ys))/2;
  P=P.map(r=>r.map(([a,b])=>[(a-cx)*s,(b-cy)*s])); const e={AK:.03,HI:.02,MD:.02,MI:.028}[k]||.022; P=P.map(r=>ring(r,e)).filter(r=>r.length>2);
  const R=P[0]; let best=[0,0,0]; const X=R.map(q=>q[0]),Y=R.map(q=>q[1]),x0=Math.min(...X),x1=Math.max(...X),y0=Math.min(...Y),y1=Math.max(...Y);
  for(let i=0;i<=60;i++)for(let j=0;j<=60;j++){const x=x0+(x1-x0)*i/60,y=y0+(y1-y0)*j/60; if(!inside(x,y,R))continue; const d=dist(x,y,R)*(1-.12*(y-y0)/(y1-y0)); if(d>best[2])best=[x,y,d]}
  const all2=P.flat(), b=[Math.min(...all2.map(q=>q[0])),Math.min(...all2.map(q=>q[1])),Math.max(...all2.map(q=>q[0])),Math.max(...all2.map(q=>q[1]))];
  const foot=x=>{let m=-9;for(const r of P)for(let i=0;i<r.length;i++){const [a,c1]=r[i],[u,v]=r[(i+1)%r.length]; if((a-x)*(u-x)<=0&&a!==u)m=Math.max(m,c1+(v-c1)*(x-a)/(u-a))}return m>-9?m:null};
  const g=b[3]; let bb=null; const M=area(R)/P.reduce((a,r)=>a+area(r),0)>.6?R:P.flat(); const mx=(Math.min(...X)+Math.max(...X))/2;
  for(let i=0;i<=40;i++)for(let j=i+1;j<=40;j++){const a=x0+(x1-x0)*i/40,c2=x0+(x1-x0)*j/40,d=c2-a;if(d<.24||d>.62)continue;const fa=foot(a),fc=foot(c2);if(fa==null||fc==null||i<2||j>38)continue;const cost=(g-fa)+(g-fc)+.55*Math.abs((a+c2)/2-(best[0]*.6+mx*.4))+.25*Math.abs(d-.42);if(!bb||cost<bb[0])bb=[cost,a,c2]}
  const fx=[bb[1],bb[2]];
  const q=v=>+v.toFixed(3); out[k]={name:n,rings:P.map(r=>r.map(z=>z.map(q))),box:b.map(q),face:best.map(q),feet:fx.map(x=>[q(x),q(foot(x))])}; }
fs.writeFileSync(require('path').join(__dirname,'../assets/states.json'),JSON.stringify(out)); console.log(Object.keys(out).length, fs.statSync(require('path').join(__dirname,'../assets/states.json')).size, out.TX.rings[0].length, out.MD.rings.map(r=>r.length), out.HI.rings.length);
