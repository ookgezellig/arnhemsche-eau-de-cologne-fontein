"""Zet de oude spelling om naar die van nu, voor de computerstem. Alleen vaste gevallen; wat overblijft, staat met de hand in de tekst."""
import re
R = [(r'\b(z|Z)oo\b', r'\1o'), (r'\b(z|Z)oo(danige?n?|als|veel|zeer|wel)\b', r'\1o\2'), (r'(?<=[a-z])sch(en?)\b', r's\1'), (r'\b([A-Za-z]+(?:nd|[leitdkm]))sch\b', r'\1s'), (r'\b(e|E)ene?n?\b(?=\s|$)', r'\1en'), (r'\b(m|z|M|Z)ijne\b', r'\1ijn'), (r'\b(h|H)are\b', r'\1aar'), (r'\b(h|H)unnen?\b', r'\1un'), (r'\b(u|U)we\b', r'\1w'), (r'oogensch', 'ogensch'),
     (r'\b(h|H)eeren\b', r'\1eren'), (r'(?<=[a-z])eele(n?)\b', r'ele\1'), (r'oole(n?)\b', r'ole\1'), (r'([bcdfghjklmnprstvwz])aare(n?)\b', r'\1are\2'), (r'oone(n?)\b', r'one\1'), (r'eere(n?)\b', r'ere\1'), (r'([bdghklmnprstvw])oore(n?)\b', r'\1ore\2'), (r'teeken', 'teken'), (r'berigt', 'bericht'), (r'nrigting', 'nrichting'), (r'\b(t|T)oegt', r'\1ocht'),
     (r'\bbizonder', 'bijzonder'), (r'abrie?k(?=ant)', 'abrik'), (r'abriekaat', 'abricaat'), (r'\b(J|j)uni?j\b', r'\1uni'), (r'\b(J|j)ulij\b', r'\1uli'), (r'gothisch', 'gotisch'), (r'onregte', 'onrechte'), (r'wereldt(?=t|\b)', 'wereld'), (r'hooge(?=[nr]?\b)', 'hoge'), (r'\bacte\b', 'akte'), (r'étalage', 'etalage'), (r'\b(q|Q)ualitei', 'kwalitei'), (r'flesch', 'fles'), (r'onderteekend', 'ondertekend'), (r'[„“«»”"]', '')]
def nu(t):
    for a, b in R: t = re.sub(a, b, t)
    return re.sub(r'  +', ' ', t)
