const {chromium}=require('playwright-core');const fs=require('fs');
(async()=>{const [,,mode,fps,a0,a1]=process.argv;
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--allow-file-access-from-files']});
const p=await b.newPage({viewport:{width:1080,height:1920}});
await p.goto('file://'+__dirname+'/'+(process.env.PAGE||'reel.html'));await p.evaluate(()=>window.ready);
fs.mkdirSync(__dirname+'/'+mode,{recursive:true});
const F=+fps;let times=[];
if(mode==='stills'){times=a0.split(',').map(Number)}else{for(let i=+a0;i<+a1;i++)times.push(i/F)}
for(let k=0;k<times.length;k++){const t=times[k];
 const d=await p.evaluate(t=>{render(t);return document.getElementById('c').toDataURL('image/jpeg',.9)},t);
 const name=mode==='stills'?`s_${t.toFixed(2)}.jpg`:`f_${String(Math.round(t*F)).padStart(5,'0')}.jpg`;
 fs.writeFileSync(`${__dirname}/${mode}/${name}`,Buffer.from(d.split(',')[1],'base64'))}
await b.close()})();
