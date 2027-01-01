"""Join src/ into one self-contained page, index.html."""
import base64,pathlib
s=pathlib.Path(__file__).parent/'src';r=lambda n:(s/n).read_text()
fonts=''.join("@font-face{font-family:Roboto;font-weight:%d;font-display:swap;src:url(data:font/woff2;base64,%s) format('woff2')}"%(w,base64.b64encode((s/f'fonts/roboto-latin-{w}-normal.woff2').read_bytes()).decode()) for w in(400,500,700))
t=r('index.html')
for k,v in(('/*ICON*/',base64.b64encode((s/'icon.svg').read_bytes()).decode()),('/*FONTS*/',fonts),('/*CSS*/',r('style.css')),('/*DATA*/',r('data.json').replace('<','\\u003c')),('/*MAP*/',r('map.json').replace('<','\\u003c')),('/*PEOPLE*/',r('people.json').replace('<','\\u003c')),('/*JS*/',r('app.js'))): t=t.replace(k,v,1)
(s.parent/'index.html').write_text(t);print(len(t))
