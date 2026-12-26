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
from lijnen import lijn

W = Path(__file__).resolve().parents[2]; UIT, R = W / 'site/geluid', 22050
TEKSTEN, STEM, TEMPO = Path(__file__).parent / 'voorleesteksten', 7, .78  # een lager tempo-getal is sneller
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


def laad(pad):
    """Laadt de stem en laat het model ook vertellen hoe lang elke klank duurt. Dat is een kleine aanvulling aan het eind van het modelbestand, alleen in het geheugen."""
    import onnxruntime
    from piper_tts import PiperVoice
    v = PiperVoice.load(str(pad)); b = Path(pad).read_bytes(); i = b.index(b'\x22\x04Ceil'); naam = re.findall(rb'\x12.([\x21-\x7e]+?)(?=\x1a|$)', b[i - 200:i])[-1]
    veld = lambda n, d: bytes([n << 3 | 2, len(d)]) + d
    o = onnxruntime.SessionOptions(); o.intra_op_num_threads = 4; v.session = onnxruntime.InferenceSession(b + veld(7, veld(12, veld(1, naam))), o, providers=['CPUExecutionProvider']); return v


def klanken(v, zin):
    """De klanken van een zin, in groepjes per gesproken woord."""
    g = [[]]
    for k in (k for z in v.phonemize(zin) for k in z + [' ']):
        if k == ' ': g.append([])
        else: g[-1].append(k)
    return [''.join(x) for x in g if x]


def woordtijden(v, zin, klank, stukken):
    """Wanneer begint elk woord van de zin? klank: de zin zoals hij wordt gezegd; stukken: het geluid met de duur per klank."""
    groep, begin, t, nieuw = [], [], 0, True
    for c in stukken:
        for a in c.phoneme_alignments:
            if a.phoneme in ' ^$': nieuw = True
            else:
                if nieuw: groep.append(''); begin.append(t); nieuw = False
                groep[-1] += a.phoneme
            t += a.num_samples
    begin.append(t); W, S = zin.split(), klank.split(); los = [''.join(klanken(v, s)) for s in S]; k = lambda s: re.sub(r'[ˈˌː.,;:!?"()\-–]', '', s)
    def deel(paren, B, na, nb, lengte):  # begintijden van B doorgeven aan A
        A = [None] * na
        for a, b in paren:
            if not (a and b): continue
            t0, t1 = B[b[0]], B[b[-1] + 1]; L = [max(1, lengte(x)) for x in a]; som = 0
            for x, l in zip(a, L): A[x] = t0 + (t1 - t0) * som / sum(L); som += l
        vol = B[-1]
        for x in range(na - 1, -1, -1): vol = A[x] = vol if A[x] is None else A[x]
        return A + [B[-1]]
    s = deel(lijn(los, groep, norm=k), begin, len(S), len(groep), lambda x: len(los[x])); return deel(lijn(W, S), s, len(W), len(S), lambda x: len(W[x]))[:-1]


def spreek(v, alineas):
    from piper_tts import SynthesisConfig
    d, tijd, nu = [], [], 0
    for alinea in alineas:
        tijd.append([])
        for zin in re.split(r'(?<=[.!?:]) +', alinea):
            tekst = zin
            for a, b in KLANK: tekst = a.sub(b, tekst) if hasattr(a, 'sub') else tekst.replace(a, b)
            c = list(v.synthesize(tekst, SynthesisConfig(speaker_id=STEM, length_scale=TEMPO, noise_scale=.5, noise_w_scale=.2), include_alignments=True))
            tijd[-1] += [[w, round((nu + t) / R, 2)] for w, t in zip(zin.split(), woordtijden(v, zin, tekst, c))]
            d += [x.audio_float_array for x in c] + [np.zeros(int(.18 * R))]; nu += sum(map(len, d[-1 - len(c):]))
        d.append(np.zeros(int(.25 * R))); nu += len(d[-1])
    a = np.concatenate(d[:-2]).astype(float); f = np.fft.rfft(a); hz = np.fft.rfftfreq(len(a), 1 / R); a = np.fft.irfft(f * np.clip((hz - 60) / 60, 0, 1), len(a))
    a *= .1 / np.sqrt(np.mean(a[abs(a) > .004] ** 2)); a[:300] *= np.linspace(0, 1, 300); a[-1500:] *= np.linspace(1, 0, 1500); return np.tanh(a * 1.2) / 1.2, tijd


def main():
    T = lees()
    if sys.argv[1] == 'lijst':
        duur = lambda p: round(float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)])))
        L = {n: duur(UIT / f'lees-{n}.mp3') for n in T}
        (W / 'site/voorlezen.js').write_text('// Gemaakt door scripts/website/maak_voorlezen.py: welke artikelen worden voorgelezen, en hoeveel seconden dat duurt\nexport const VOORLEZEN = ' + json.dumps(L, indent=1) + ';\n', 'utf-8'); print(len(L), 'artikelen,', sum(L.values()) // 60, 'minuten,', sum(p.stat().st_size for p in UIT.glob('lees-*.mp3')) // 1024, 'kB'); return
    v = laad(Path(sys.argv[1]) / 'nl_NL-mls-medium.onnx'); np.random.seed(1876)
    for n in sys.argv[2:] or T:
        if (UIT / f'lees-{n}.mp3').exists(): continue  # al gemaakt; gooi het bestand weg om het opnieuw te doen
        a, tijd = spreek(v, T[n]); (UIT / f'lees-{n}.json').write_text(json.dumps({'alineas': tijd}, ensure_ascii=False, separators=(',', ':')), 'utf-8'); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(R), '-ac', '1', '-i', '-', '-b:a', '40k', '-map_metadata', '-1', str(UIT / f'lees-{n}.mp3')], input=a.astype('<f4').tobytes(), check=True); print(n, f'{len(a) / R:.1f} s, piek {abs(a).max():.2f}', flush=True)


if __name__ == '__main__': main()
