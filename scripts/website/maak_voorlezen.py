"""Laat de eerste regels van elk artikel voorlezen, door een man en een vrouw: site/geluid/lees-<naam>-man.mp3 en -vrouw.mp3.

De woorden staan zo in het artikel. De oude spelling is modern geschreven en afkortingen zijn voluit, omdat de computerstem
ze anders verkeerd uitspreekt. Begint een uitsnede midden in een zin, dan begint het voorlezen bij de eerste hele zin.
De stemmen komen uit hetzelfde pakket als de gesprekjes, zie maak_gesprekken.py.

    python scripts/website/maak_voorlezen.py <map met nl_NL-mls-medium.onnx> [man|vrouw]
    python scripts/website/maak_voorlezen.py lijst        schrijft site/voorlezen.js
"""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np

W = Path(__file__).resolve().parents[2]; UIT, R = W / 'site/geluid', 22050
STEM = {'man': (7, 1.2), 'vrouw': (24, 1.14)}
TEKST = {
    '1875-11-09-arnhemsche-courant': 'Dat onze nationale nijverheid waardig op de wereldtentoonstelling vertegenwoordigd zal worden, aan vele lezers zullen daarvan voorbeelden bekend zijn. Maar wij betwijfelen of zij meer in het oog zal vallen dan door hetgeen de heren Van den Bergh en Verwaaijen derwaarts zullen zenden. Wij waren in de gelegenheid de kolossale etalage te zien, die in de Arnhemse Zinkfabriek van de heer Van der Made daarvoor werd gemaakt.',
    '1875-11-10-dagblad-van-zuidholland': 'De Arnhemse fabrikanten wensen te Philadelphia te tonen, dat zij met Keulen kunnen mededingen naar de prijs. Een kolossale etalage wordt daartoe gereed gemaakt, naar een smaakvolle tekening van de heer Cuypers, architect te Amsterdam. Dit toestel bestaat uit een zes meter hoge fontein, van zink, op een voetstuk met ontvangbekkens ter breedte van vijf meter.',
    '1875-12-21-java-bode': 'Dat onze nationale nijverheid, zo schrijft de Arnhemse Courant, waardig op de wereldtentoonstelling vertegenwoordigd zal worden, aan vele lezers zullen daarvan voorbeelden bekend zijn. Wij waren in de gelegenheid de kolossale etalage te zien, die in de Arnhemse Zinkfabriek van de heer Van der Made daarvoor werd gemaakt.',
    '1875-12-28-nieuws-van-den-dag': 'De Arnhemse eau de cologne-fabriek heeft hen, die de Wereldtentoonstelling te Philadelphia niet zullen kunnen bezoeken, in de gelegenheid gesteld om thans in een der zalen van het Paleis voor Volksvlijt in ogenschouw te nemen hetgeen door die fabriek in Philadelphia zal worden geëxposeerd. Het is natuurlijk niets anders als eau de cologne, in prachtige flacons van verschillende grootte en vorm vervat.',
    '1875-12-29-dagblad-van-zuidholland': 'Amsterdam, 27 december. Reeds voor enige tijd werd gemeld, dat de Arnhemse eau de cologne-fabriek voornemens was met haar uitmuntend, welriekend product krachtig op te treden in de wereldwedstrijd te Philadelphia. Of zij dit met smaak zal doen, kan het Nederlands publiek thans beoordelen bij een bezoek aan het Paleis voor Volksvlijt, waar de etalage nu is tentoongesteld.',
    '1875-12-31-arnhemsche-courant': 'In de Amsterdamse bladen wordt met lof melding gemaakt van de etalage der Arnhemse Eau de Cologne Fabriek, die thans in het Paleis voor Volksvlijt ter bezichtiging is gesteld. De sierlijke fontein met haar ornamenten, uit de zinkfabriek van de heer Van der Made, beantwoordt geheel aan hetgeen wij ervan verwachtten.',
    'advertentie-1876': 'Paleis voor Volksvlijt. Ter bezichtiging gesteld voor slechts weinige dagen, van des morgens twaalf tot vier uur: de Monster-etalage van de Arnhemse Eau de Cologne Fabriek, vervaardigd door de architect P. J. H. Cuypers, en bestemd voor de Internationale Tentoonstelling te Philadelphia. Entree vijfentwintig cent.',
    '1876-01-07-nieuwe-goessche-courant': 'Reeds voor enige tijd werd gemeld, dat de Arnhemse Eau de Cologne-fabriek voornemens was met haar uitmuntend, welriekend product krachtig op te treden in de wereldwedstrijd te Philadelphia. Of zij dit met smaak zal doen, kan het Nederlandse publiek thans beoordelen bij een bezoek aan het Paleis voor Volksvlijt te Amsterdam.',
    '1876-05-15-nieuws-van-den-dag': 'Intussen staarde ik op de Moorse kiosk, op het onderwijs, op de tekeningen van bruggen en andere publieke werken, ambachtsscholen, op de kleden van Deventer en Delft, de collectieve tentoonstelling van de industrie van Tilburg, de wollen dekens van Zaalberg. Verderop zag ik de fontein van Eau de Cologne van Arnhem.',
    '1876-07-25-nieuws-van-den-dag': 'Doch de dames zijn spoedig gelukkig en tevreden, want slechts een stap verder vinden zij wat altijd het vrouwelijk hart behaagde: colognewater in soorten. De etalage der Koninklijke Arnhemse Eau de Colognefabriek is geplaatst voor het bureau der Nederlandse Hoofdcommissie; ik durf zeggen op geen al te gunstige stelling, maar niettemin ontvangt zij ruimschoots haar aandeel van de bezoekers.',
    '1876-09-04-dagblad-van-zuidholland': 'Geen inzending in onze Hollandse afdeling is vooral in de warme augustusdagen ons aangenamer te vermelden dan de nette kolossale expositie der Arnhemse Eau de Cologne-fabriek, die reeds te Amsterdam door velen werd bewonderd. Vonden sommigen de etalage te midden der naakte wanden van het Paleis voor Volksvlijt wat te bont van kleur, hier te Philadelphia maakt ze een uitstekend effect.',
    '1876-09-22-nieuws-van-den-dag': 'Voor het overige was het de onplezierigste dag die ik hier ooit doorbracht. Toen ik het Nederlands paviljoen binnentrad, vond ik vriend Brinkman op reis, en de heer Starke van de Eau de Cologne-fontein dood en begraven. De heer Starke was een jongmens, die het hart op de rechte plaats scheen te zitten, trouw op zijn post, onvermoeid in het doen van zijn plicht.',
    '1877-03-24-arnhemsche-courant': 'Welk een eigenaardig en treffend schouwspel levert de fraaie Nutszaal op! Zij is als het ware in een tuin herschapen, die tot een wandeling langs de smaakvol gerangschikte voorwerpen van allerlei aard uitnoodt. De kolossale vergulde beeldengroep, afkomstig van de etalage der Arnhemse Eau de Cologne-fabriek op de tentoonstelling te Philadelphia, in het midden.',
    '1878-02-04-arnhemsche-courant': 'Departement Arnhem der Maatschappij tot Nut van het Algemeen. Bezichtiging van de etalage met werkende fonteinen der Koninklijke Arnhemse Eau de Cologne-Fabriek, bestemd voor de aanstaande Tentoonstelling te Parijs, en bekroond met de Medaille op die te Philadelphia.',
    '1878-07-31-rotterdamsch-nieuwsblad': 'Eindelijk noemde ik de Koninklijke Arnhemse Eau de Cologne-fabriek als een onzer voornaamste inzenders. Het maken van parfumerie-artikelen is een bij ons nieuwe tak van industrie, en daarom een gelukkig verschijnsel, vooral als zij met zoveel energie en succes beoefend wordt. Jammer evenwel dat zijn etalage van zoveel smakeloosheid getuigt.',
    '1878-10-07-dagblad-van-zuidholland': 'Voldoende voorlichting vond ik eigenlijk alleen bij het ingezondene door de Arnhemse eau de cologne-fabriek. Daar waren twee heren en een jonge dame bij geposteerd, die haar taak ijverig vervulden. Maar welke taak? In het voorbijgaan zij eerst nog gezegd, dat ik ook de etalage van deze fabriek niet mooi vind.',
    '1879-08-25-rotterdamsch-nieuwsblad': 'Maar wat men ons niet vergeven zou, dat wij oversloegen, is de prachtige etalage van de Arnhemse eau de colognefabriek, waarmee we voor ditmaal eindigen. Een keurig geheel vormt de etalage, of liever, één aanmerking vergunne men ons, zou zij vormen, indien dat voetstuk niet zo verbazend plomp was uitgevallen. Dat bederft veel.',
    '2017-12-arnhems-historisch-tijdschrift-deel-2-voorkant': 'Er is geen officieel bedrijfsarchief van de Arnhemse Eau de Colognefabriek bewaard gebleven. Toch laat de fascinerende geschiedenis van deze onderneming zich op hoofdlijnen, en soms in details, reconstrueren aan de hand van toevallig bewaard gebleven fragmentarische documentatie in online en fysieke bibliotheken, archieven en beeldbanken.',
    '2018-11-krant-5-jaar-delpher': 'Een welriekende fontein uit Arnhem. Het Rijksmuseum en het Amsterdamse Centraal Station behoren tot de bekendste ontwerpen van de architect Pierre Cuypers. Minder bekend, maar veel geuriger, is zijn ontwerp voor een eau de cologne-fontein die in 1876 in Philadelphia damesharten sneller deed kloppen.',
}

KLANK = [('Cuypers', 'Kuipers'), ('P. J. H.', 'Pee Jee Haa'), ('Philadelphia', 'Filadelfia'), ('Verwaaijen', 'Verwaaien'), ('Pierre', 'Pjèr'), ('1876', 'achttienzesenzeventig'), ('27 december', 'zevenentwintig december'), ('online', 'onlain'), (re.compile('eau de cologne ?-?fabriek', re.I), 'oo de kolonje fabriek'), (re.compile('eau de cologne', re.I), 'oo de kolonje'), ('colognewater', 'kolonjewater')]


def spreek(v, wie, tekst):
    from piper_tts import SynthesisConfig
    for a, b in KLANK: tekst = a.sub(b, tekst) if hasattr(a, 'sub') else tekst.replace(a, b)
    s, tempo = STEM[wie]; d = []
    for zin in re.split(r'(?<=[.!?:]) +', tekst): d += [np.concatenate([c.audio_float_array for c in v.synthesize(zin, SynthesisConfig(speaker_id=s, length_scale=tempo, noise_scale=.5, noise_w_scale=.6))]), np.zeros(int(.38 * R))]
    a = np.concatenate(d[:-1]).astype(float); f = np.fft.rfft(a); hz = np.fft.rfftfreq(len(a), 1 / R); a = np.fft.irfft(f * np.clip((hz - 60) / 60, 0, 1), len(a))
    a *= .1 / np.sqrt(np.mean(a[abs(a) > .004] ** 2)); a[:300] *= np.linspace(0, 1, 300); a[-1500:] *= np.linspace(1, 0, 1500); return np.tanh(a * 1.2) / 1.2


def main():
    if sys.argv[1] == 'lijst':
        duur = lambda p: round(float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)])), 1)
        L = {n: {w: duur(UIT / f'lees-{n}-{w}.mp3') for w in STEM} for n in TEKST}
        (W / 'site/voorlezen.js').write_text('// Gemaakt door scripts/website/maak_voorlezen.py: welke artikelen worden voorgelezen, en hoeveel seconden dat duurt\nexport const VOORLEZEN = ' + json.dumps(L, indent=1) + ';\n', 'utf-8'); print(len(L), 'artikelen,', sum(p.stat().st_size for p in UIT.glob('lees-*.mp3')) // 1024, 'kB'); return
    from piper_tts import PiperVoice
    v = PiperVoice.load(str(Path(sys.argv[1]) / 'nl_NL-mls-medium.onnx')); np.random.seed(1876)
    for w in sys.argv[2:] or STEM:
        for n, t in TEKST.items():
            if (UIT / f'lees-{n}-{w}.mp3').exists(): continue  # al gemaakt; gooi het bestand weg om het opnieuw te doen
            a = spreek(v, w, t); subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(R), '-ac', '1', '-i', '-', '-q:a', '6', '-map_metadata', '-1', str(UIT / f'lees-{n}-{w}.mp3')], input=a.astype('<f4').tobytes(), check=True); print(w, n, f'{len(a) / R:.1f} s, piek {abs(a).max():.2f}')


if __name__ == '__main__': main()
