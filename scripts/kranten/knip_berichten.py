"""Knipt de krantenberichten over de fontein uit de paginascans van Delpher.
Gebruik: python scripts/kranten/knip_berichten.py [werkmap [naam ...]]
Haalt per bericht de paginascan op, op ware grootte, en knipt het bericht uit. Loopt een bericht
over twee kolommen of pagina's, dan komen de delen onder elkaar. Verder wordt niets aan het beeld veranderd.
Vakken zijn in de maten van de tekstherkenning (ALTO): x, boven, onder, breedte."""
import sys, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
UIT = Path(__file__).resolve().parents[2] / 'bronnen' / 'kranten'
KB = 'https://imageviewer.kb.nl/ImagingService/imagingService?id=%s:image&w=6000'
ALTO = 'https://resolver.kb.nl/resolve?urn=%s:alto'
# naam: [(pagina, (x, boven, onder, breedte)), ...]
BERICHTEN = {
 '1875-11-09-arnhemsche-courant': [('MMKB08:000086642:mpeg21:p001', (962, 3334, 3856, 850)), ('MMKB08:000086642:mpeg21:p001', (1853, 1174, 2957, 850))],
 '1875-11-10-dagblad-van-zuidholland': [('MMKB19:000884114:mpeg21:p00001', (4282, 3335, 4960, 815))],
 '1875-12-21-java-bode': [('ddd:010485063:mpeg21:p004', (84, 3112, 5152, 1000))],
 '1875-12-28-nieuws-van-den-dag': [('ddd:010062343:mpeg21:p003', (40, 1768, 2494, 860))],
 '1875-12-29-dagblad-van-zuidholland': [('MMKB19:000884155:mpeg21:p00002', (4704, 3044, 3742, 770))],
 '1875-12-31-arnhemsche-courant': [('MMKB08:000086688:mpeg21:p002', (148, 1496, 1945, 862))],
 '1876-05-15-nieuws-van-den-dag': [('ddd:010062539:mpeg21:p005', (1750, 1918, 3498, 848)), ('ddd:010062539:mpeg21:p005', (2614, 625, 3494, 852))],
 '1876-07-25-nieuws-van-den-dag': [('ddd:010062602:mpeg21:p002', (104, 3900, 5250, 853)), ('ddd:010062602:mpeg21:p002', (974, 3898, 5250, 851)), ('ddd:010062602:mpeg21:p002', (1841, 3892, 5248, 848)), ('ddd:010062602:mpeg21:p002', (2706, 3888, 5250, 858)), ('ddd:010062602:mpeg21:p003', (108, 3914, 5240, 850))],
 '1876-09-04-dagblad-van-zuidholland': [('MMKB19:000887056:mpeg21:p00005', (2665, 5938, 7140, 831)), ('MMKB19:000887056:mpeg21:p00005', (3422, 196, 1427, 821))],
 '1876-09-22-nieuws-van-den-dag': [('ddd:010062663:mpeg21:p002', (884, 1057, 3655, 852)), ('ddd:010062663:mpeg21:p002', (1750, 22, 3658, 846)), ('ddd:010062663:mpeg21:p002', (2614, 18, 774, 850))],
 '1877-03-24-arnhemsche-courant': [('MMKB08:000095138:mpeg21:p002', (1152, 1212, 3552, 850))],
 '1878-07-31-rotterdamsch-nieuwsblad': [('ddd:011006246:mpeg21:p005', (2494, 2064, 5742, 783)), ('ddd:011006246:mpeg21:p005', (3284, 674, 5701, 783))],
 '1878-10-07-dagblad-van-zuidholland': [('MMKB19:003585031:mpeg21:p00001', (600, 3522, 7315, 829)), ('MMKB19:003585031:mpeg21:p00001', (1424, 1500, 7312, 832)), ('MMKB19:003585031:mpeg21:p00001', (2250, 1500, 7312, 835)), ('MMKB19:003585031:mpeg21:p00001', (3084, 1495, 7312, 831)), ('MMKB19:003585031:mpeg21:p00001', (3914, 1495, 2104, 812))],
 '1879-08-25-rotterdamsch-nieuwsblad': [('ddd:011006498:mpeg21:p005', (845, 3968, 5705, 797)), ('ddd:011006498:mpeg21:p005', (1645, 628, 5705, 803)), ('ddd:011006498:mpeg21:p005', (2452, 628, 2099, 806))],
 # later toegevoegd: meer over de fontein en over de fabriek, zie meer_berichten.json
 '1873-12-10-arnhemsche-courant': [('MMKB08:000090759:mpeg21:p002', (1960, 1113, 1390, 900))],
 '1874-01-01-arnhemsche-courant': [('MMKB08:000086286:mpeg21:p006', (150, 2262, 2835, 890))],
 '1874-01-05-arnhemsche-courant': [('MMKB08:000086289:mpeg21:p005', (930, 1180, 1620, 890))],
 '1875-03-20-arnhemsche-courant': [('MMKB08:000093434:mpeg21:p003', (2665, 2495, 3455, 890))],
 '1875-12-01-nieuws-van-den-dag': [('ddd:010062321:mpeg21:p008', (2895, 2868, 3600, 1405))],
 '1876-01-01-vaderland': [('MMKB23:001400001:mpeg21:p00005', (1895, 4755, 5946, 850))],
 '1876-01-09-tilburgsche-courant': [('ddd:010186847:mpeg21:p004', (110, 1990, 2750, 1620))],
 '1876-03-01-arnhemsche-courant': [('MMKB08:000089781:mpeg21:p004', (165, 3025, 3640, 900))],
 '1876-03-25-arnhemsche-courant': [('MMKB08:000089802:mpeg21:p002', (1025, 775, 1085, 890))],
 '1876-06-24-zwolsche-courant': [('MMHCO01:000068832:mpeg21:p005', (100, 1550, 1912, 1975))],
 '1876-10-14-arnhemsche-courant': [('MMKB08:000087335:mpeg21:p004', (985, 125, 3445, 2590))],
 '1876-12-06-algemeen-handelsblad': [('ddd:010100998:mpeg21:p004', (1995, 3798, 4090, 990))],
 '1877-03-23-arnhemsche-courant': [('MMKB08:000095137:mpeg21:p002', (140, 4115, 4662, 900))],
 '1877-12-15-noordbrabantsche-courant': [('MMSADB01:000008486:mpeg21:p005', (1825, 1682, 1890, 870))],
 '1878-04-19-bataviaasch-handelsblad': [('ddd:110535393:mpeg21:p002', (1085, 80, 812, 2070))],
 '1878-06-13-utrechtsch-dagblad': [('MMUTRA04:253128160:mpeg21:p00001', (268, 4794, 6432, 832)), ('MMUTRA04:253128160:mpeg21:p00001', (1128, 4782, 6428, 830)), ('MMUTRA04:253128160:mpeg21:p00001', (1992, 4780, 6424, 832)), ('MMUTRA04:253128160:mpeg21:p00001', (2852, 4781, 6416, 838)), ('MMUTRA04:253128160:mpeg21:p00001', (3721, 4776, 6413, 835)), ('MMUTRA04:253128160:mpeg21:p00002', (281, 5083, 6262, 831)), ('MMUTRA04:253128160:mpeg21:p00002', (1148, 5085, 6252, 829))],
 '1878-06-13-vaderland': [('MMKB23:001403136:mpeg21:p00001', (2598, 4270, 5052, 820)), ('MMKB23:001403136:mpeg21:p00001', (3437, 1300, 5052, 812)), ('MMKB23:001403136:mpeg21:p00001', (4270, 1300, 5048, 815)), ('MMKB23:001403136:mpeg21:p00002', (206, 438, 2504, 836))],
 '1878-06-17-nieuws-van-den-dag': [('ddd:010061496:mpeg21:p007', (97, 713, 4094, 836)), ('ddd:010061496:mpeg21:p007', (944, 715, 3688, 845))],
 '1878-06-19-algemeen-handelsblad': [('ddd:010102467:mpeg21:p005', (172, 910, 6792, 966)), ('ddd:010102467:mpeg21:p005', (1150, 887, 3556, 965))],
 '1879-02-14-locomotief': [('ddd:010289458:mpeg21:p003', (880, 5365, 6690, 840))],
 '1879-08-21-soerabaijasch-handelsblad': [('ddd:011085325:mpeg21:p001', (90, 1976, 5150, 920)), ('ddd:011085325:mpeg21:p001', (1015, 1626, 5130, 915)), ('ddd:011085325:mpeg21:p001', (1940, 1624, 5130, 910)), ('ddd:011085325:mpeg21:p001', (2855, 1626, 5130, 912)), ('ddd:011085325:mpeg21:p001', (3780, 1626, 5118, 925)), ('ddd:011085325:mpeg21:p002', (80, 118, 530, 912))],
 '1879-10-08-leeuwarder-courant': [('ddd:010587424:mpeg21:p004', (90, 3335, 4190, 890))],
 '1880-12-07-arnhemsche-courant': [('MMKB08:000090646:mpeg21:p003', (2830, 2550, 3785, 890))],
 '1881-12-06-nieuws-van-den-dag': [('ddd:010063621:mpeg21:p004', (660, 3005, 4780, 575))],
 '1886-05-27-nieuws-van-den-dag': [('ddd:010086427:mpeg21:p007', (1795, 1330, 2050, 565))],
 '1897-12-30-arnhemsche-courant': [('MMKB08:000093929:mpeg21:p006', (2835, 300, 1145, 880))],
 '1898-02-01-groninger-courant': [('MMRHCG04:234931022:mpeg21:p00002', (265, 2580, 3275, 825))],
 '1907-07-30-arnhemsche-courant': [('MMKB08:000096977:mpeg21:p003', (160, 950, 1442, 860))],
 # de jaren na 1897 en twee advertenties uit de Commons-categorie, waarvan de krantenpagina is teruggevonden
 '1878-09-20-makassaarsch-handelsblad': [('MMKB19:000588075:mpeg21:p00003', (230, 1515, 2275, 2170))],
 '1881-07-21-grondwet': [('MMGARO01:000168313:mpeg21:p004', (1712, 2790, 3560, 800))],
 '1898-02-02-nieuws-van-den-dag': [('ddd:010125830:mpeg21:p003', (3003, 1992, 2478, 590))],
 '1898-08-21-bredasche-courant': [('MMSAB05:259495143:mpeg21:p00006', (2985, 3430, 5290, 905))],
 '1898-09-23-volksdagblad': [('MMKB19:002058145:mpeg21:p00002', (3028, 1905, 3500, 825))],
 '1899-01-01-staatscourant': [('MMKB08:000173012:mpeg21:p025', (1400, 3925, 4480, 1345)), ('MMKB08:000173012:mpeg21:p026', (535, 165, 1122, 1262))],
 '1899-07-10-arnhemsche-courant': [('MMKB08:000094173:mpeg21:p010', (1112, 1645, 5500, 872)), ('MMKB08:000094173:mpeg21:p010', (1994, 225, 4066, 875))],
 '1900-04-24-arnhemsche-courant': [('MMKB08:000094596:mpeg21:p003', (965, 1760, 2480, 1790))],
 '1905-03-28-arnhemsche-courant': [('MMKB08:000097017:mpeg21:p008', (1105, 130, 1376, 860))],
 '1905-06-21-arnhemsche-courant': [('MMKB08:000096148:mpeg21:p003', (2718, 195, 1252, 890))],
 '1937-05-01-arnhemsche-courant': [('MMKB08:000110181:mpeg21:p005', (3385, 2190, 2484, 800))],
}
def haal(url, pad):
    if not pad.exists():
        with urllib.request.urlopen(url, timeout=60) as r: pad.write_bytes(r.read())
    return pad
def main(werk, alleen=()):
    from knip_noten import blad, knip
    keus = {n: d for n, d in BERICHTEN.items() if not alleen or n in alleen}; werk.mkdir(parents=True, exist_ok=True); UIT.mkdir(exist_ok=True)
    with ThreadPoolExecutor(3) as ex: list(ex.map(lambda p: blad(p, werk) and None, sorted({p for d in keus.values() for p, _ in d})))
    for n, delen in keus.items(): print(n, knip(delen, UIT / (n + '.jpg'), werk), flush=True)
if __name__ == '__main__':
    main(Path(sys.argv[1] if len(sys.argv) > 1 else 'krantenwerk'), sys.argv[2:])
