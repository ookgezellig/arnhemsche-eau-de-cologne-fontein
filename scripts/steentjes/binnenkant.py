"""Maakt het beeld van de binnenkant van de doos: zakjes met steentjes en het bouwboekje. Verzonnen, net als de doos zelf.
Gebruik: python scripts/steentjes/binnenkant.py"""
import io,json,math,random
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
R=Path(__file__).resolve().parents[2]
random.seed(1876)
KL=['#c4281c','#e8b13a','#1f6b45','#f2efe6','#9ea3a8','#2b2b2f','#8fc4d6','#7b1f1a','#caa04a']
def steen(x,y,k,h,s=1.):
    n=random.choice((1,2,2,3,4));b=17*n;top=''.join(f'<ellipse cx="{8.5+17*i}" cy="-1" rx="5.4" ry="3" fill="{k}" stroke="#0003"/>' for i in range(n))
    return f'<g transform="translate({x:.0f} {y:.0f}) rotate({h:.0f}) scale({s})">{top}<rect width="{b}" height="15" rx="1.5" fill="{k}" stroke="#0004"/><rect y="0" width="{b}" height="4" fill="#fff3"/></g>'
def zak(x,y,b,h,nr,kl,draai):
    D=''.join(steen(random.uniform(x+14,x+b-62),random.uniform(y+58+(h-90)*.12,y+h-34),random.choice(kl),random.uniform(0,360) if 0 else random.uniform(-80,80),random.uniform(.9,1.2)) for _ in range(int(b*h/520)))
    vorm=f'M{x},{y+20} Q{x+b/2},{y+8} {x+b},{y+20} L{x+b-4},{y+h*.5} L{x+b},{y+h} Q{x+b/2},{y+h+9} {x},{y+h} L{x+5},{y+h*.5}Z'
    return f'''<g transform="rotate({draai} {x+b/2} {y+h/2})"><path d="{vorm}" fill="#0007" transform="translate(5 9)" filter="url(#w)"/><clipPath id="c{nr}"><path d="{vorm}"/></clipPath><path d="{vorm}" fill="#dfe6e8" fill-opacity=".34"/><g clip-path="url(#c{nr})">{D}
    <path d="M{x+b*.12},{y} L{x+b*.3},{y} L{x+b*.16},{y+h+20} L{x},{y+h+20}Z" fill="#fff" fill-opacity=".20"/><path d="M{x+b*.78},{y} L{x+b*.86},{y} L{x+b*.7},{y+h+20} L{x+b*.66},{y+h+20}Z" fill="#fff" fill-opacity=".16"/><rect x="{x}" y="{y+6}" width="{b}" height="24" fill="#fff" fill-opacity=".45"/></g><path d="{vorm}" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="2"/>
    <circle cx="{x+b/2}" cy="{y+70}" r="27" fill="#faf5e8" stroke="#3a1610" stroke-width="2"/><text x="{x+b/2}" y="{y+83}" text-anchor="middle" font-family="G" font-size="38" fill="#3a1610">{nr}</text></g>'''
svg=''.join([zak(30,40,390,350,1,KL[:3]+KL[5:6],-3),zak(455,30,410,330,2,[KL[0],KL[3],KL[6]],2),zak(40,430,360,370,3,KL[4:6]+KL[3:4],2),zak(45,835,390,330,4,[KL[1],KL[8],KL[2]],-2),zak(470,880,390,295,5,[KL[3],KL[6],KL[2],KL[0]],3)])
html=f'''<meta charset="utf-8"><style>@font-face{{font-family:G;src:url(site/fonts/grenze-latin-700-normal.woff2)}}*{{margin:0;box-sizing:border-box}}body{{width:900px;height:1200px;background:#b98d5c;overflow:hidden;position:relative}}svg{{position:absolute;inset:0}}
.in{{position:absolute;inset:0;box-shadow:inset 0 0 90px 20px #3a200cbb}}.boek{{position:absolute;left:395px;top:318px;width:415px;transform:rotate(4deg);box-shadow:0 14px 26px #000a,0 0 0 1px #0006,5px 5px 0 #efe7d6,7px 7px 0 #8a7a60}}.boek img{{display:block;width:100%}}</style>
<svg viewBox="0 0 900 1200"><filter id="w"><feGaussianBlur stdDeviation="7"/></filter><filter id="k"><feTurbulence type="fractalNoise" baseFrequency=".9 .06" numOctaves="2"/><feColorMatrix values="0 0 0 0 .3 0 0 0 0 .18 0 0 0 0 .08 0 0 0 .35 0"/></filter><rect width="900" height="1200" filter="url(#k)"/>{svg}</svg><div class="boek"><img src="site/beelden/steentjes/kant-voorkant.webp"></div><div class="in"></div>'''
f=R/'_binnenkant.html';f.write_text(html,encoding='utf-8')
try:
    with sync_playwright() as p:
        b=p.chromium.launch();s=b.new_page(viewport=dict(width=900,height=1200),device_scale_factor=1.6);s.goto(f.as_uri());s.evaluate('document.fonts.ready');Image.open(io.BytesIO(s.screenshot())).convert('RGB').save(R/'site/beelden/steentjes/binnenkant.webp',quality=82,method=6);b.close()
finally:f.unlink()
