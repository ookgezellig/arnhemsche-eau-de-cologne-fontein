"""Laat elk artikel helemaal voorlezen door een mannenstem van de computer: site/geluid/lees-<naam>.mp3.

De teksten staan in voorleesteksten/. De woorden staan zo in het artikel. De oude spelling is modern geschreven en
afkortingen zijn voluit, omdat de computerstem ze anders verkeerd uitspreekt. Een zin die op de uitsnede niet compleet is,
wordt overgeslagen. Van de twee artikelen in het Arnhems Historisch Tijdschrift worden de noten en bijschriften niet gelezen.
De stem komt uit hetzelfde pakket als de gesprekjes, zie maak_gesprekken.py.

    python scripts/website/maak_voorlezen.py <map met nl_NL-mls-medium.onnx> [namen]
    python scripts/website/maak_voorlezen.py lijst        schrijft site/voorlezen.js
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np

W = Path(__file__).resolve().parents[2]; UIT, R = W / 'site/geluid', 22050
TEKSTEN, STEM, TEMPO = Path(__file__).parent / 'voorleesteksten', 7, 1.04  # een lager tempo-getal is sneller
def lees():
    T = {}
    for f in sorted(TEKSTEN.glob('*.txt')):
        for deel in re.split(r'(?m)^## ', f.read_text('utf-8'))[1:]: naam, tekst = deel.split('\n', 1); T[naam.strip()] = [' '.join(a.split()) for a in re.split(r'\n\s*\n', tekst.strip())]
    return T


EEN = 'nul een twee drie vier vijf zes zeven acht negen tien elf twaalf dertien veertien vijftien zestien zeventien achttien negentien'.split()
TIEN = '. . twintig dertig veertig vijftig zestig zeventig tachtig negentig'.split()
def getal(n): return EEN[n] if n < 20 else TIEN[n // 10] if n % 10 == 0 else EEN[n % 10] + ('ën' if EEN[n % 10][-1] == 'e' else 'en') + TIEN[n // 10]
def jaar(m): h, r = divmod(int(m[0]), 100); return getal(h) + ('honderd' if r <= 20 else '') + (getal(r) if r else '')
LETTER = dict(zip('ABCDEFGHIJKLMNOPRSTVW', 'aa bee see dee ee ef gee haa ie jee kaa el em en oo pee er es tee vee wee'.split()))


KLANK = [('Cuypers', 'Kuipers'), ('Philadelphia', 'Filadelfia'), ('Verwaaijen', 'Verwaaien'), ('Pierre', 'Pjèr'), (re.compile(r'\b1[5-9]\d\d\b(?! (?:ton|gulden|liter))'), jaar), (re.compile(r'\b([A-Z])\.(?=[A-Z ])'), lambda m: LETTER.get(m[1], m[1]) + ' '), ('Heinz', 'Heints'), ('27 december', 'zevenentwintig december'), ('online', 'onlain'), (re.compile('eau de cologne ?-?fabriek', re.I), 'oo de kolonje fabriek'), (re.compile('eau de cologne', re.I), 'oo de kolonje'), ('colognewater', 'kolonjewater')]


def spreek(v, alineas):
    from piper_tts import SynthesisConfig
    d = []
    for tekst in alineas:
        for a, b in KLANK: tekst = a.sub(b, tekst) if hasattr(a, 'sub') else tekst.replace(a, b)
        for zin in re.split(r'(?<=[.!?:]) +', tekst): d += [np.concatenate([c.audio_float_array for c in v.synthesize(zin, SynthesisConfig(speaker_id=STEM, length_scale=TEMPO, noise_scale=.5, noise_w_scale=.6))]), np.zeros(int(.3 * R))]
        d.append(np.zeros(int(.35 * R)))
    a = np.concatenate(d[:-2]).astype(float); f = np.fft.rfft(a); hz = np.fft.rfftfreq(len(a), 1 / R); a = np.fft.irfft(f * np.clip((hz - 60) / 60, 0, 1), len(a))
    a *= .1 / np.sqrt(np.mean(a[abs(a) > .004] ** 2)); a[:300] *= np.linspace(0, 1, 300); a[-1500:] *= np.linspace(1, 0, 1500); return np.tanh(a * 1.2) / 1.2


def main():
    T = lees()
    if sys.argv[1] == 'lijst':
        duur = lambda p: round(float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)])))
        L = {n: duur(UIT / f'lees-{n}.mp3') for n in T}
        (W / 'site/voorlezen.js').write_text('// Gemaakt door scripts/website/maak_voorlezen.py: welke artikelen worden voorgelezen, en hoeveel seconden dat duurt\nexport const VOORLEZEN = ' + json.dumps(L, indent=1) + ';\n', 'utf-8'); print(len(L), 'artikelen,', sum(L.values()) // 60, 'minuten,', sum(p.stat().st_size for p in UIT.glob('lees-*.mp3')) // 1024, 'kB'); return
    from piper_tts import PiperVoice
    v = PiperVoice.load(str(Path(sys.argv[1]) / 'nl_NL-mls-medium.onnx')); np.random.seed(1876)
    for n in sys.argv[2:] or T:
        if (UIT / f'lees-{n}.mp3').exists(): continue  # al gemaakt; gooi het bestand weg om het opnieuw te doen
        a = spreek(v, T[n]); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(R), '-ac', '1', '-i', '-', '-b:a', '40k', '-map_metadata', '-1', str(UIT / f'lees-{n}.mp3')], input=a.astype('<f4').tobytes(), check=True); print(n, f'{len(a) / R:.1f} s, piek {abs(a).max():.2f}', flush=True)


if __name__ == '__main__': main()
