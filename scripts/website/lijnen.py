"""Legt twee rijen woorden naast elkaar die niet precies gelijk zijn, zoals oude en nieuwe spelling. Een woord mag bij meer woorden horen."""
import re, unicodedata


def kaal(s): return re.sub(r'[^\w]', '', ''.join(c for c in unicodedata.normalize('NFD', s.lower()) if not unicodedata.combining(c)))


def afstand(a, b):
    r = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        v, r[0] = r[0], i
        for j, y in enumerate(b, 1): v, r[j] = r[j], min(r[j] + 1, r[j - 1] + 1, v + (x != y))
    return r[-1]


def lijn(A, B, band=60, meer=3, norm=kaal, vast=None):
    """Geeft een lijst van ([plekken in A], [plekken in B]). Een lege lijst betekent: hoort nergens bij. vast: grootste schuine stand tussen A en B."""
    A, B = [norm(a) for a in A], [norm(b) for b in B]; n, m = len(A), len(B); oo = 1e9; K = [{} for _ in range(n + 1)]; K[0][0] = (0, None); memo = {}
    def kost(a, b):
        if (a, b) not in memo: memo[a, b] = afstand(a, b)
        return memo[a, b]
    stap = [(1, 1)] + [(1, k) for k in range(2, meer + 1)] + [(k, 1) for k in range(2, meer + 1)] + [(2, 2)]
    for i in range(n + 1):
        midden = i * m / max(n, 1); laag, hoog = max(0, int(midden - band)), min(m, int(midden + band))
        for j in range(laag, hoog + 1):
            if j not in K[i]: continue
            c = K[i][j][0]
            def zet(p, q, k):
                if k < K[p].get(q, (oo,))[0]: K[p][q] = (k, (i, j))
            if j < m: zet(i, j + 1, c + .75 * len(B[j]) + .05)
            if i < n: zet(i + 1, j, c + .75 * len(A[i]) + .05)
            for x, y in stap:
                if i + x <= n and j + y <= m: zet(i + x, j + y, c + kost(''.join(A[i:i + x]), ''.join(B[j:j + y])) + .15 * (x + y - 2))
    uit, p = [], (n, m)
    while K[p[0]][p[1]][1]: o = K[p[0]][p[1]][1]; uit.append((list(range(o[0], p[0])), list(range(o[1], p[1])))); p = o
    return uit[::-1]
