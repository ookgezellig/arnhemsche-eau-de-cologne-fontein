# Leeuw op het zuiltje, naar foto 3: hondachtig slank, gegroefde borst, losse voorpoten, tenen, hoekige kop, spitse oren. Geen manen: die zijn op de foto niet te zien.
B=[]
v=lambda p:'['+', '.join('0' if x==0 else f'{round(x,2)} mm' for x in p)+']'
w=lambda d:v(d) if isinstance(d,(list,tuple)) else f'{d} mm'
def limb(P,d,bl,pair=True):B.append(f"limb([{', '.join(map(v,P))}], d: [{', '.join(map(w,d))}]{', pair: true' if pair else ''}, blend: {bl} mm)")
def ball(p,d,bl,pair=True):B.append(f"ball({v(p)}, d: {w(d)}{', pair: true' if pair else ''}, blend: {bl} mm)")
def slab(a,b,h,p,r,bl,c=.5):B.append(f"slab(rect({a} mm, {b} mm, corner: {c} mm), {h} mm, on: xy, round: {r} mm, at: {v(p)}, blend: {bl} mm)")
def cutl(P,d,bl):B.append(f"cut([limb([{', '.join(map(v,P))}], d: [{', '.join(map(w,d))}])], blend: {bl} mm)")
def beide(P,d,bl):
    for s in(1,-1):cutl([(s*x,y,z) for x,y,z in P],d,bl)
slab(10.5,10.5,1.6,(0,0,79.7),.2,.05,1)
# romp en nek
limb([(0,1.9,84.5),(0,.8,89.3),(0,-.5,93.8),(0,-.2,98),(0,0,101.2),(0,-.6,103.6)],[(5.4,5.8,6),(4,5.2,6),(4.8,5.9,6),(3.7,4.5,5),(3.4,4,4),(4,4.5,4)],.5,False)
# twee spierbanden van de keel naar de schouders, met een groef ertussen
limb([(.85,-1.7,101),(1.0,-2.4,97.6),(1.4,-3.1,93.8),(1.75,-3,91.2)],[1.5,1.8,2.3,2],.18)
cutl([(0,-2.8,100),(0,-3.6,97),(0,-4.3,93.2),(0,-3.8,90.2)],[.8,1,1.2,1.4],.08)
# schouder, losse rechte voorpoot met elleboog
ball((2.0,-1.1,92.6),(2.7,4,6),.5)
limb([(2.0,-2.6,92),(1.95,-3.4,88.7),(1.85,-3,86.6),(1.85,-3.5,83.6),(1.85,-3.6,81.6)],[2.6,2.0,1.65,1.6,1.8],.25)
ball((2.05,-2.2,89.2),(1.5,2.2,2.2),.25)
# dij, onderbeen schuin naar de hiel, voet
ball((3.05,1.7,85.6),(3.2,5.4,7.6),.45)
limb([(3.9,-1.4,87.6),(4.35,-.3,84.6),(4.2,2.4,81.7)],[2.1,1.7,1.4],.12)
limb([(4.2,2.6,81.2),(4.25,-2.2,81.1)],[1.4,1.8],.12)
ball((1.95,-4,81.1),(2.5,2.4,1.6),.15);
for x in(.92,1.6,2.28,2.96):limb([(1.95+(x-1.95)*.75,-4,81.9),(x,-5,81.45),(x+.02,-5.55,80.6)],[.6,.78,.5],.04)
for x in(3.7,4.3,4.9):limb([(4.25+(x-4.25)*.8,-1.9,81.8),(x,-3.1,81.4),(x,-3.6,80.6)],[.6,.76,.5],.04)
# korte vachtlokken op de flank
for i,z in enumerate((90.2,91.3,92.4,93.5)):limb([(2.0,.2,z),(2.3,1.2,z+.15),(1.75,2.3,z+.6)],[1.1,1,.5],.06)
# staart met kwast, over de rechterdij omhoog
limb([(0,4.4,82.2),(2.2,5.1,84),(3.5,4.2,87.2),(3.55,2.9,89.6)],[1.4,1.15,1,.95],.15,False)
limb([(3.7,3.1,89.4),(3.3,1.8,90.6),(3.5,.9,89.8)],[1,1.5,.5],.1,False)
# kop: plat van boven, hoekig, snuit voor de stang
ball((0,-1,104.7),(5.3,5.8,4.6),.3,False)
slab(4,3.6,1.3,(0,-1.4,106.5),.35,.25)
ball((1.95,-1.9,104.1),(1.7,3,3.1),.3)
slab(3.1,3.2,1.9,(0,-4.9,104.75),.4,.15)
limb([(0,-3,106.9),(0,-6.1,105.75)],[1.5,1.25],.12,False)
ball((.85,-5.9,104.6),(1.7,1.8,1.5),.18)
B.append("cut([ball([1.55 mm, -4.6 mm, 105.75 mm], d: [1.5 mm, 1.5 mm, 1.1 mm])], blend: 0.08 mm)");B.append("cut([ball([-1.55 mm, -4.6 mm, 105.75 mm], d: [1.5 mm, 1.5 mm, 1.1 mm])], blend: 0.08 mm)")
ball((1.4,-3.95,105.75),.95,.04)
limb([(.4,-4.1,106.45),(1.4,-3.9,106.85),(2.3,-2.6,106.3)],[.85,1.1,.7],.28)
ball((0,-6.75,105.55),(1.7,.9,1),.05,False)
limb([(1.1,-6.1,104.3),(1.05,-5.95,103.1)],[.8,.45],.08)
# onderkaak met puntige baardlokken
slab(2.9,4,1.3,(0,-3.9,100.55),.3,.3)
limb([(0,-5.9,100.8),(1.1,-5.6,100.8),(1.6,-3.6,100.9)],[1,.9,.9],.15)
for a,b,d in(((.5,-5.4,100.2),(.55,-5.6,99),.95),((1.35,-4.2,100.2),(1.6,-4.3,98.9),.95),((1.75,-2.6,100.9),(2.25,-2.6,99.5),1.1),((1.8,-1,101.5),(2.45,-.9,100.1),1.1)):limb([a,b],[d,.35],.12)
# spitse oren, schuin naar buiten en naar achteren
limb([(1.7,-1,106.2),(2.7,.1,107.3),(3.6,1.2,108.2)],[(2.2,2.8,2.2),(1.6,2.1,1.6),.45],.15)
beide([(2.25,-1.5,107.2),(2.85,-.6,107.9),(3.35,.2,108.4)],[.8,.8,.3],.05)
LEEUW="\n  // Zittende leeuw naar foto 3: slank en hondachtig, naar buiten kijkend (-y), met de stang in de bek\n  leeuw = sculpt([\n    "+",\n    ".join(B)+"\n  ], blend: 0.3 mm, detail: 0.2 mm)\n"
