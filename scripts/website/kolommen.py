"""Legt een lang krantenartikel in kolommen naast elkaar, zoals in de krant. Voor de muur in de 3D-zaal.

In bronnen/kranten/ is elk artikel een enkele strook, in leesvolgorde onder elkaar. In de lezer schuif je daar gewoon
doorheen, maar aan de muur zou een lange brief een onleesbaar lint zijn. Hier wordt hij daarom in stukken geknipt, steeds in het wit tussen twee regels. Er valt niets weg."""
import numpy as np
from PIL import Image

GRENS, WIT = 3.2, .06  # vanaf deze verhouding hoog op breed worden het kolommen; WIT: ruimte tussen de kolommen, in kolombreedtes


def stukken(im, n=0):
    """[(boven, onder)] van elke kolom. Een korte strook blijft heel. n: het aantal stukken, als dat al vaststaat."""
    b, h = im.size
    if not n and h / b <= GRENS: return [(0, h)]
    n = n or max(2, round((h / b * .95) ** .5)); a = np.asarray(im.convert('L'), float); inkt = np.convolve((np.median(a, 1)[:, None] - a > 45)[:, b // 20:-b // 20].mean(1), np.ones(5) / 5, 'same'); snee = [0]
    for i in range(1, n):
        m, s = round(h * i / n), round(b * .09); z = slice(m - s, m + s); v = inkt[z]; laag = np.flatnonzero(v <= v.min() + .004); snee.append(m - s + int(laag[len(laag) // 2] if np.ptp(laag) < 12 else laag[np.abs(laag - s).argmin()]))
    snee.append(h); return list(zip(snee, snee[1:]))


def leg(im):
    """Het beeld in kolommen, met de kleur van het papier ertussen."""
    S = stukken(im); b = im.width
    if len(S) == 1: return im
    w = round(b * WIT); kleur = tuple(int(x) for x in np.percentile(np.asarray(im)[::9, ::9].reshape(-1, 3), 80, axis=0)); vel = Image.new('RGB', (b * len(S) + w * (len(S) - 1), max(o - y for y, o in S)), kleur)
    for i, (y, o) in enumerate(S): vel.paste(im.crop((0, y, b, o)), (i * (b + w), 0))
    return vel

