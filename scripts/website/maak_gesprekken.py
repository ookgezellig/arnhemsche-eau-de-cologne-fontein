"""Maakt de gesprekjes in de zaal: site/geluid/gesprek-00.mp3 enzovoort, een bestand per groepje bezoekers.

De zinnen zijn verzonnen. Woorden en feiten erin komen uit de krantenberichten, zie bronnen/kranten/README.md.
De stemmen zijn van de computer: Piper (piper-tts) met het stemmenpakket nl_NL-mls-medium, gemaakt van
Multilingual LibriSpeech (https://openslr.org/94/, CC BY 4.0). Kinderstemmen zijn vrouwenstemmen die trager zijn
uitgesproken en daarna sneller afgespeeld: zo gaan toonhoogte en klankkleur samen omhoog.

    pip install piper-tts        (en ffmpeg op het pad)
    python scripts/website/maak_gesprekken.py <map met nl_NL-mls-medium.onnx> [nummers]
"""
import subprocess, sys
from pathlib import Path
import numpy as np
from piper_tts import PiperVoice, SynthesisConfig

UIT = Path(__file__).resolve().parents[2] / 'site' / 'geluid'
R = 22050
# naam: (spreker in het pakket, tempo, hoger, sterkte)
STEM = {
    'heer': (7, 1.12, 1, 1), 'oude heer': (41, 1.0, 1, 1), 'vader': (40, 1.0, .97, 1), 'man': (51, 1.1, 1, 1), 'oom': (45, 1.12, 1, 1), 'jongeman': (49, .9, 1, 1),
    'dame': (24, 1.0, 1, 1), 'mevrouw': (46, .95, 1, 1), 'moeder': (23, 1.12, 1, 1), 'vriendin': (10, .98, 1, 1), 'zus': (14, 1.15, 1, 1), 'jonge moeder': (48, .95, 1, 1), 'echtgenote': (9, 1.12, 1, 1),
    'meisje': (6, 1.2, 1.2, .8), 'klein meisje': (35, .82, 1.27, .8), 'jongen': (26, 1.1, 1.22, .85), 'jongetje': (2, 1.15, 1.3, .8),
}
# Volgorde als in site/bezoekers.js. Een getal is een stilte in seconden.
GESPREK = [
    [('heer', 'Hier staat het, in de Arnhemsche Courant.'), .7, ('dame', 'Wat schrijven ze?'), .8, ('heer', 'Zes meter hoog, zeggen ze.'), .5, ('dame', 'Zes meter? Zo hoog lijkt hij niet.'), 6,
     ('heer', 'En driehonderd liter eau de cologne.'), .9, ('dame', 'Dat is genoeg voor een hele dag.'), 9, ('dame', 'Zullen we straks nog even gaan kijken?'), .6, ('heer', 'Dat is goed, lieve.'), 8],
    [5, ('mevrouw', 'Hm. Uit Arnhem.'), 14, ('mevrouw', 'Wat een sierlijke fontein.'), 19],
    [9, ('jongeman', 'Van zink. Dat zou je niet zeggen.'), 21, ('jongeman', 'Een kwartje entree. Dat valt mee.'), 13],
    [('meisje', 'Mama, wat staat daar?'), .7, ('moeder', 'Dat gaat over de fontein, kind.'), 1.1, ('meisje', 'Mag ik straks ruiken?'), .6, ('moeder', 'Straks. Eerst even lezen.'), 11, ('meisje', 'Zijn dat echte draken?'), .7, ('moeder', 'Nee hoor. Zachtjes praten.'), 13],
    [7, ('oude heer', 'Naar Philadelphia. Dat is een heel eind varen.'), 17, ('oude heer', 'Nationale nijverheid. Mooi.'), 15],
    [('vriendin', 'Ruikt u het ook?'), .7, ('zus', 'Ja, heerlijk fris.'), 1.4, ('vriendin', 'Ik kreeg een flesje mee, voor niets.'), .6, ('zus', 'Echt waar? Dat wil ik ook.'), 8, ('zus', 'Een beetje bont van kleur, vindt u niet?'), .9, ('vriendin', 'Ach, ik vind het wel vrolijk.'), 10],
    [4, ('jongen', 'Vader, wie heeft hem gemaakt?'), .8, ('man', 'Meneer Cuypers heeft hem getekend.'), .9, ('jongen', 'En wie heeft hem gebouwd?'), .7, ('man', 'De zinkfabriek van Van der Made.'), 12, ('jongen', 'Gaat hij echt naar Amerika?'), .7, ('man', 'Met de boot, jongen.'), 11],
    [3, ('jonge moeder', 'Stil maar, kleintje.'), 9, ('jonge moeder', 'Kijk eens, wat mooi. Zie je het water?'), 16, ('jonge moeder', 'Ga maar lekker slapen.'), 12],
    [2, ('jongetje', 'Papa, kijk! Leeuwen!'), .7, ('vader', 'Ja, tel ze maar eens.'), 1.6, ('jongetje', 'Een, twee, drie, vier.'), 1.2, ('vader', 'Heel goed. En wie staat daar bovenop?'), .8, ('jongetje', 'Een mevrouw!'), 10, ('jongetje', 'Is dat echt goud?'), .7, ('vader', 'Nee, dat is verf.'), 12],
    [6, ('echtgenote', 'Prachtig, die drie kommen.'), .8, ('oom', 'En kijk eens naar die ridders.'), 1.1, ('echtgenote', 'Wat een werk moet dat zijn geweest.'), 9, ('oom', 'Het wapen van Nederland, zie je dat?'), .8, ('echtgenote', 'Ja. En al die flesjes eromheen.'), 14],
    [8, ('klein meisje', 'Wat ruikt het lekker!'), 17, ('klein meisje', 'Kijk, het water springt!'), 20],
]


def spreek(v, wie, zin):
    s, tempo, hoger, sterk = STEM[wie]
    a = np.concatenate([c.audio_float_array for c in v.synthesize(zin, SynthesisConfig(speaker_id=s, length_scale=1.12 * tempo * hoger, noise_scale=.55, noise_w_scale=.6))]).astype(float)
    if hoger != 1: a = np.interp(np.arange(0, len(a) - 1, hoger), np.arange(len(a)), a)
    f = np.fft.rfft(a); hz = np.fft.rfftfreq(len(a), 1 / R); a = np.fft.irfft(f * np.clip((hz - 60) / 60, 0, 1), len(a))
    e = np.sqrt(np.convolve(a * a, np.ones(441) / 441, 'same')); luid = np.where(e > e.max() * .04)[0]; a = a[max(0, luid[0] - 900):luid[-1] + 2600]
    a *= .09 * sterk / np.sqrt(np.mean(a * a)); n = 300; a[:n] *= np.linspace(0, 1, n); a[-1500:] *= np.linspace(1, 0, 1500)
    return np.tanh(a * 1.4) / 1.4


def main():
    v = PiperVoice.load(str(Path(sys.argv[1]) / 'nl_NL-mls-medium.onnx')); UIT.mkdir(exist_ok=True); np.random.seed(1876)
    for i, g in enumerate(GESPREK):
        if len(sys.argv) > 2 and str(i) not in sys.argv[2:]: continue
        a = np.concatenate([np.zeros(int(x * (1.5 if x >= 5 else 1) * R)) if isinstance(x, (int, float)) else spreek(v, *x) for x in g])
        p = subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(R), '-ac', '1', '-i', '-', '-q:a', '6', '-map_metadata', '-1', str(UIT / f'gesprek-{i:02}.mp3')], input=a.astype('<f4').tobytes()); p.check_returncode()
        print(f'gesprek {i:2}: {len(a) / R:5.1f} s, piek {abs(a).max():.2f}')


if __name__ == '__main__': main()
