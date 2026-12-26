"""Maakt PROMPTS.md uit het gesprekslogboek van Claude Code.

Gebruik: python scripts/prompts_bijwerken.py <logboek.jsonl> [meer logboeken ...]

Neemt alleen over wat in het gesprek te lezen was: de ingesproken prompts, de
antwoorden op keuzevragen en de antwoorden van Claude. Technische context die de
app meestuurt, gereedschapsuitvoer en gedachten van Claude blijven eruit.

Geplakte beelden komen in site/beelden/gesprek. Een beeld wordt pas getoond als het in
scripts/gesprek_beelden.json staat: met "alt" (nagekeken, met een omschrijving) of met
"weg" (niet tonen, met de reden). Nieuwe beelden noemt het script, om eerst na te kijken.
"""
import base64
import hashlib
import io
import json
import re
import sys
from datetime import datetime
from pathlib import Path

KOP = """# Prompts

Dit is het gesprek waarin dit project is gemaakt, in volgorde. De prompts van Olaf
zijn grotendeels ingesproken en letterlijk overgenomen, met spraakherkenningsfouten
en al ("Kuipers" is bijvoorbeeld Cuypers). Meegestuurde beelden staan
erbij. Tijden zijn lokale tijd.

Dit bestand wordt gemaakt met `scripts/prompts_bijwerken.py`. Pas het niet met de
hand aan, want dan raken wijzigingen verloren.
"""


HOOFD = Path(__file__).resolve().parent.parent
LIJST = HOOFD / "scripts" / "gesprek_beelden.json"
BEELDEN = json.loads(LIJST.read_text(encoding="utf-8")) if LIJST.exists() else {}
NIEUW = []


def beeld(blok):
    """Bewaart een nagekeken beeld voor de website en geeft de verwijzing in Markdown."""
    ruw = base64.b64decode((blok.get("source") or {}).get("data") or "")
    if not ruw:
        return "*[afbeelding]*"
    naam = hashlib.md5(ruw).hexdigest()[:8]
    keus = BEELDEN.get(naam)
    if not keus:
        NIEUW.append((naam, ruw))
        return "*[afbeelding]*"
    if "weg" in keus:
        return f"*[afbeelding weggelaten: {keus['weg']}]*"
    doel = HOOFD / "site" / "beelden" / "gesprek" / f"{naam}.webp"
    if not doel.exists():
        from PIL import Image
        doel.parent.mkdir(parents=True, exist_ok=True)
        im = Image.open(io.BytesIO(ruw)).convert("RGB")
        im.thumbnail((1600, 1600))
        im.save(doel, quality=80)
    return f"![{keus['alt']}](site/beelden/gesprek/{naam}.webp)"


def schoon(tekst):
    for tag in ("system-reminder", "artifact-view-context"):
        tekst = re.sub(rf"<{tag}\b.*?</{tag}>", "", tekst, flags=re.S)
    tekst = re.sub(r"\[Image: source:[^\]]*\]", "", tekst)
    # Paden van de eigen schijf: binnen de repo relatief, daarbuiten alleen de bestandsnaam.
    tekst = re.sub(r"[A-Z]:[\\/][^\"\n]*?arnhemsche-eau-de-cologne-fontein(?:[\\/]|\b)", " ", tekst)
    tekst = re.sub(r"[A-Z]:[\\/][^\"\n]*?github-repos[\\/]", " ", tekst)
    tekst = re.sub(r"\"[A-Z]:[\\/][^\"\n]*[\\/]([^\"\\/\n]+)\"", r'"\1"', tekst)
    tekst = re.sub(r"[A-Z]:[\\/]Users[\\/][^\\/\s]+", "~", tekst)
    tekst = re.sub(r"[\w.+-]+@[\w-]+\.[\w.]+", "[e-mailadres]", tekst)
    return tekst.strip()


def tekst_van(inhoud):
    if isinstance(inhoud, str):
        return inhoud
    delen = []
    for blok in inhoud or []:
        if blok.get("type") == "text":
            delen.append(blok["text"])
        elif blok.get("type") == "image":
            delen.append(beeld(blok))
    return "\n\n".join(delen)


def is_mens(d):
    return (d.get("origin") or {}).get("kind") == "human"


def lees(pad):
    """Geeft (tijd, soort, tekst) voor elk zichtbaar bericht."""
    for regel in Path(pad).read_text(encoding="utf-8").splitlines():
        d = json.loads(regel)
        if d.get("isSidechain") or d.get("isMeta"):
            continue
        soort, tijd = d.get("type"), d.get("timestamp")
        bericht = d.get("message") or {}
        if soort == "user" and is_mens(d):
            yield tijd, "prompt", tekst_van(bericht.get("content"))
        elif soort == "attachment":
            a = d["attachment"]
            if a.get("type") == "queued_command" and (is_mens(a) or is_mens(d)):
                yield tijd, "prompt", tekst_van(a.get("prompt"))
        elif soort == "user" and isinstance(d.get("toolUseResult"), dict):
            antwoorden = d["toolUseResult"].get("answers")
            if isinstance(antwoorden, dict):
                regels = [f"- {v}\n  **{a}**" for v, a in antwoorden.items()
                          if not str(a).startswith("[User did not answer")]
                if regels:
                    yield tijd, "keuze", "\n".join(regels)
        elif soort == "assistant":
            t = tekst_van([b for b in bericht.get("content", []) if b.get("type") == "text"])
            if t.strip():
                yield tijd, "antwoord", t


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    berichten = sorted((b for p in sys.argv[1:] for b in lees(p)), key=lambda b: b[0])
    uit, nummer, dag = [KOP], 0, None
    for tijd, soort, tekst in berichten:
        tekst = schoon(tekst)
        if not tekst:
            continue
        t = datetime.fromisoformat(tijd.replace("Z", "+00:00")).astimezone()
        if t.date() != dag:
            dag = t.date()
            uit.append(f"\n## {dag:%d-%m-%Y}\n")
        if soort == "prompt":
            nummer += 1
            citaat = "\n".join(("> " + r).rstrip() for r in tekst.splitlines())
            uit.append(f"\n### Prompt {nummer} ({t:%H:%M})\n\n{citaat}\n")
        elif soort == "keuze":
            uit.append(f"\n**Keuzes van Olaf** ({t:%H:%M})\n\n{tekst}\n")
        else:
            uit.append(f"\n**Claude** ({t:%H:%M})\n\n{tekst}\n")
    doel = Path(__file__).resolve().parent.parent / "PROMPTS.md"
    doel.write_text("\n".join(uit), encoding="utf-8", newline="\n")
    print(f"{doel.name}: {nummer} prompts")
    if NIEUW:
        import tempfile
        for naam, ruw in dict(NIEUW).items():
            f = Path(tempfile.gettempdir()) / f"gesprek-{naam}.png"
            f.write_bytes(ruw)
            print("nog nakijken, niet getoond:", f)
    # dezelfde tekst als leesbare pagina op de website
    sys.path.insert(0, str(Path(__file__).resolve().parent / "website"))
    from bouw import gesprek
    gesprek()


if __name__ == "__main__":
    main()
