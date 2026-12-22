// node lines.js sample.js [DC]  -> numbered lines to record (all speakers, or just one)
const e=require(require('path').resolve(process.argv[2]));e.S.lines.forEach((l,i)=>{if(!process.argv[3]||l.who===process.argv[3])console.log(`${i+1}. ${process.argv[3]?'':l.who+': '}${l.s}`)});
