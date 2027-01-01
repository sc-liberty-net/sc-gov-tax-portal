// Renders the favicon files and the link preview card. Needs Playwright and Pillow.
// usage: node tools/make_images.js   (set CHROME to a Chrome path if Playwright has no browser of its own)
const fs=require('fs'),path=require('path'),{execFileSync}=require('child_process'),{chromium}=require('playwright');
const root=path.join(__dirname,'..'),svg=fs.readFileSync(root+'/src/icon.svg','utf8');
(async()=>{
  const b=await chromium.launch({executablePath:process.env.CHROME||undefined});
  const p=await b.newPage({viewport:{width:1200,height:630}});
  await p.goto('file://'+root+'/index.html');
  await p.evaluate(svg=>{
    const art=roadArt();
    document.body.innerHTML=`<style>
.card{position:fixed;border-radius:0;inset:0;background:#0a1f40;color:#fff;font-family:Roboto;overflow:hidden}
.card .map{position:absolute;inset:0;width:1200px;height:560px;opacity:.75}
.card .sh{position:absolute;inset:0;background:linear-gradient(90deg,#0a1f40 0,rgba(10,31,64,.86) 50%,rgba(10,31,64,.05) 88%)}
.card .br{position:absolute;left:72px;top:56px;display:flex;align-items:center;gap:20px;font-size:36px}
.card .br svg{width:60px;height:60px;border-radius:12px;box-shadow:0 0 0 2px rgba(255,255,255,.35)}
.card h1{position:absolute;left:72px;top:160px;width:900px;margin:0;font-size:96px;line-height:1.06;font-weight:700;color:#fff;letter-spacing:-1px}
.card p{position:absolute;left:72px;top:400px;width:800px;margin:0;font-size:36px;line-height:1.35;color:#fff}
.card .d{position:absolute;left:0;right:0;bottom:0;height:70px;background:#fff1cc;color:#3b2c00;display:flex;align-items:center;padding-left:72px;font-size:28px}
</style><div class="card"><svg class="map" viewBox="-3900 -1500 5200 2427" preserveAspectRatio="xMidYMid slice">${art}</svg><div class="sh"></div>
<div class="br">${svg}<span><b>Voluntary</b> Tax Portal</span></div><h1>Choose Where Your Taxes Go</h1>
<p>From a whole state department down to the block in front of your house.</p>
<div class="d"><span><b>Demonstration Only.</b> Not a State of South Carolina website.</span></div></div>`;
  },svg);
  await p.evaluate(()=>document.fonts.ready);
  await p.screenshot({path:root+'/preview.png'});
  const q=await b.newPage();
  for(const[n,s]of[['apple-touch-icon.png',180],['.i48.png',48],['.i32.png',32],['.i16.png',16]]){
    await q.setViewportSize({width:s,height:s});
    // iOS rounds the corners itself, so its icon is a full square
    await q.setContent(`<style>*{margin:0}svg{display:block;width:${s}px;height:${s}px}</style>`+(s==180?svg.replace('rx="6"',''):svg));
    await q.screenshot({path:root+'/'+n,omitBackground:true});
  }
  await b.close();
  execFileSync('python3',['-c',`from PIL import Image
import os
r='${root}/'
f=[Image.open(r+'.i%d.png'%s).convert('RGBA') for s in(48,32,16)]
f[0].save(r+'favicon.ico',sizes=[(48,48),(32,32),(16,16)],append_images=f[1:])
Image.open(r+'preview.png').convert('RGB').save(r+'preview.png',optimize=True)
[os.remove(r+'.i%d.png'%s) for s in(48,32,16)]`]);
})();
