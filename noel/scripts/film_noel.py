"""« Bip bip » : le moniteur cardiaque tricoté. Trois pics réguliers traversent le pull, le battement suivant fait un sapin,
puis les bips jouent Jingle Bells (domaine public) et chaque note accroche une boule. numpy seul, sans Blender, sans crédit.
python3 film_noel.py [images d'essai séparées par des virgules]"""
import numpy as np, os, sys, math, wave, trajet as TR; from PIL import Image
from motif import grille
W, H, IPS = 720, 900, 24; TOTAL = TR.TOTAL; OUT = '../rendus/film/noel'; os.makedirs(OUT, exist_ok=True)
essai = [int(i) for i in sys.argv[1].split(',')] if len(sys.argv) > 1 and sys.argv[1][0].isdigit() else None
if '--son' not in sys.argv and not essai and os.environ.get('PART', '0/1').startswith('0/'):
    for f in os.listdir(OUT): os.remove(OUT + '/' + f)
A = np.asarray(Image.open('../finales/pull.png').convert('RGB'), np.float32) / 255; h0, w0 = A.shape[:2]
LARG, S, CY = 69.0, .76, -1.2; k = w0 / LARG; M = grille(); nu = grille(False, False); lig = grille(True, False); R, C = M.shape
SAPIN = (lig == 1) & (nu == 0); TEXTE = (M == 1) & (lig == 0); BOUGE = SAPIN | TEXTE
cx = lambda c, k=k: (c - C / 2 + .5 + LARG / 2) * k                        # centre d'une maille, en pixels de l'image d'origine
cy = lambda r, k=k, S=S: h0 / 2 - ((R / 2 - r - .5) * S - CY) * k
# ------------------------------------------------ le pull nu : chaque maille crème remplacée par une rouge du même rang
yy, xx = np.mgrid[0:h0, 0:w0]; gx = xx / k - LARG / 2; gy = CY + (h0 / 2 - yy) / k
r_ = np.clip(np.floor(R / 2 - gy / S).astype(int), 0, R - 1); c_ = np.clip(np.floor(gx + C / 2).astype(int), 0, C - 1)
LIBRE = ~BOUGE; ok = LIBRE.copy(); besoin = np.zeros((R, C), bool)
for a in (-2, -1, 0, 1, 2):
    for b in (-1, 0, 1):
        ok &= np.roll(np.roll(LIBRE, a, 0), b, 1); besoin |= np.roll(np.roll(BOUGE, a, 0), b, 1)
src = np.zeros((R, C), int)
for r in range(R):
    for c in np.nonzero(besoin[r])[0]:
        l = [d for d in range(-C, C) if 5 <= c + d < C - 5 and ok[r, c + d] and nu[r, c + d] == nu[r, c]]
        if l: src[r, c] = min(l, key=abs)
NU = A[yy, np.clip(np.round(xx + src[r_, c_] * k).astype(int), 0, w0 - 1)]
et = (np.abs(gx) < 9.3) & (gy < -35.2) & (gy > -42); NU = np.where((besoin[r_, c_] & ~et)[..., None], NU, A)
# ------------------------------------------------ la forme exacte d'une maille crème, relevée sur les points isolés du jacquard
seules = [(r, c) for r in range(24, 33) for c in range(6, C - 6) if nu[r, c] and nu[r - 1:r + 2, c - 1:c + 2].sum() == 1]
mh, mw = int(S * k * 1.55), int(k * .95)
def fen(I, r, c): y, x = int(round(cy(r))), int(round(cx(c))); return I[y - mh:y + mh + 1, x - mw:x + mw + 1]
creme = np.mean([np.clip((fen(A, r, c)[..., 1] - .10) / .38, 0, 1) for r, c in seules], 0)
MAILLE = np.clip((creme - .26) / .36, 0, 1).astype(np.float32)
v = NU[..., 0] / max(1e-3, np.median(NU[..., 0])); CR = np.clip(np.array([.80, .77, .705], np.float32) * (0.30 + 0.70 * v[..., None]) , 0, .93)
def masque(B):
    m = np.zeros((h0, w0), np.float32)
    for r, c in zip(*np.nonzero(B)):
        y, x = int(round(cy(r))), int(round(cx(c))); y0, y1, x0, x1 = max(0, y - mh), min(h0, y + mh + 1), max(0, x - mw), min(w0, x + mw + 1)
        if y1 > y0 and x1 > x0: m[y0:y1, x0:x1] = np.maximum(m[y0:y1, x0:x1], MAILLE[y0 - y + mh:y1 - y + mh, x0 - x + mw:x1 - x + mw])
    return m
def red(a):
    a = (np.clip(a, 0, 1) * 255).astype(np.uint8); return np.asarray(Image.fromarray(a).resize((W, H), Image.LANCZOS), np.float32) / 255
NU_, CR_ = red(NU), red(CR); q = W / LARG
# ------------------------------------------------ le tracé d'un moniteur : des pics réguliers
base = 86; PICS = [13, 38, 63]; MONI = np.zeros((R, C), bool); hm = np.full(C, float(base))
pts = [(-2, base)]
for p in PICS: pts += [(p - 9, base), (p - 7.5, base - 4), (p - 6, base), (p - 4, base), (p - 3, base + 4), (p, base - 34), (p + 3, base + 12), (p + 4.4, base), (p + 6.5, base), (p + 8, base - 6), (p + 9.8, base)]
pts += [(C + 2, base)]
for (x0, y0), (x1, y1) in zip(pts[:-1], pts[1:]):
    for s in np.linspace(0, 1, int(max(abs(x1 - x0), abs(y1 - y0)) * 4) + 1):
        x, y = int(round(x0 + (x1 - x0) * s)), int(round(y0 + (y1 - y0) * s))
        for dx in (0, 1):
            for dy in (0, 1):
                if 0 <= x + dx < C: MONI[y + dy, x + dx] = True
xs, ys = zip(*pts); hm = np.interp(np.arange(C), xs, ys)
hs = np.array([np.nonzero(SAPIN[:, j])[0].mean() if SAPIN[:, j].any() else base for j in range(C)]); hs = np.convolve(np.pad(hs, 4, 'edge'), np.ones(9) / 9, 'valid')
# ------------------------------------------------ le temps
TJ, NOIRE = TR.TJ, TR.NOIRE; D1 = 3 * NOIRE * C / 25; T1 = TJ - 18 * NOIRE - PICS[0] / C * D1        # trois bips réguliers, un toutes les trois noires
cime = int(np.argmin(hs)); PG = int(np.argmax(hs[:cime])); PD = cime + int(np.argmax(hs[cime:])); D2 = 2 * NOIRE * C / (cime - PG); T2 = TJ - 6 * NOIRE - cime / C * D2; TT = TJ - 3 * NOIRE   # le sapin monte en deux noires
front1 = lambda t: (t - T1) / D1 * C; front2 = lambda t: (t - T2) / D2 * C
SI, RE, SOL, LA = 987.77, 1174.66, 783.99, 880.0
AIR = [(0, 1, SI), (1, 1, SI), (2, 2, SI), (4, 1, SI), (5, 1, SI), (6, 2, SI), (8, 1, SI), (9, 1, RE), (10, 1.5, SOL), (11.5, .5, LA), (12, 3, SI)]
BOULES = [(50, 0), (59, 3), (62, -4), (67, 1), (73, 5), (74, -5), (79, 0), (81, 8), (82, -8), (87, -3), (88, 6)]
BIP = [T1 + p / C * D1 for p in PICS]; passe = lambda c: T2 + c / C * D2
NOTES = [(t, .085, SI) for t in BIP] + [(TJ + b * NOIRE, d * NOIRE * .62, f) for b, d, f in AIR]
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32); GX = XX / q - LARG / 2; GY = CY + (H / 2 - YY) / q
CC = np.arange(C)[None] + .5; H_TXT = np.where(TEXTE, CC / C, 9)
def bilin(I, x, y):
    x = np.clip(x, 0, W - 1.001); y = np.clip(y, 0, H - 1.001); x0 = x.astype(int); y0 = y.astype(int); fx = (x - x0)[..., None]; fy = (y - y0)[..., None]
    return (I[y0, x0] * (1 - fx) + I[y0, x0 + 1] * fx) * (1 - fy) + (I[y0 + 1, x0] * (1 - fx) + I[y0 + 1, x0 + 1] * fx) * fy
cache = {}
def image(i):
    t = i / IPS; f1, f2 = front1(t), front2(t)
    B = (MONI & (CC <= f1) & (CC > f2 + 5)) | (SAPIN & (CC <= f2)) | (H_TXT <= min(1, (t - TT) / .55))      # le tracé suivant efface l'ancien, comme sur un moniteur
    for (b, d, f), (r, dc) in zip(AIR, BOULES):
        if t >= TJ + b * NOIRE: B[r, C // 2 + dc] = True; B[r, C // 2 + dc - 1] = True; B[r + 1, C // 2 + dc] = True; B[r + 1, C // 2 + dc - 1] = True
    cle = B.tobytes()
    if cle not in cache: cache.clear(); cache[cle] = red(np.repeat(masque(B)[..., None], 3, 2))
    m = cache[cle]; I = NU_ * (1 - m) + CR_ * m
    Z = np.zeros((H, W), np.float32); bosse = lambda x, r, a, sx, sy: a * np.exp(-((GX - (x - C / 2)) ** 2 / sx + (GY - (R / 2 - r) * S) ** 2 / sy))
    if -3 < f1 < C + 3: Z += bosse(f1, np.interp(f1, np.arange(C), hm), 2.6, 16, 34)
    if -3 < f2 < C + 3: Z += bosse(f2, np.interp(f2, np.arange(C), hs), 3.2, 30, 60)
    for (b, d, f), (r, dc) in zip(AIR, BOULES):
        u = t - TJ - b * NOIRE
        if 0 <= u < .8: e = math.exp(-u * 7) * min(1, (u + .02) / .05); Z += bosse(C / 2 + dc, r + .5, 2.4, 14, 14) * e + bosse(C / 2, 68, 2.0, 190, 260) * e
    for p, h in zip(PICS, BIP):
        u = t - h
        if 0 <= u < 1: Z += bosse(p, base - 12, 2.6, 60, 130) * max(math.exp(-u * 6), .55 * math.exp(-(u - .25) * 6) if u > .25 else 0) * min(1, (u + .02) / .05)
    u = t - passe(cime)
    if 0 <= u < 1: Z += bosse(C / 2, hs[cime] + 3, 3.0, 40, 40) * math.exp(-u * 5) * min(1, (u + .02) / .05)
    dzy, dzx = np.gradient(Z); dzx = dzx * q; dzy = dzy * q
    I = bilin(I, XX - Z * GX / 153 * q + dzx * 1.5, YY + Z * (GY - CY) / 153 * q + dzy * 1.5)
    lum = np.clip(1 + .42 * (dzx * .70 + dzy * .62), .45, 1.38)
    Image.fromarray((np.clip(I * lum[..., None], 0, 1) * 255).astype(np.uint8)).save(f'{OUT}/{i:04d}.jpg', quality=94)
# ------------------------------------------------ la fin : la ligne de vie revient, passe sous la boîte ouverte et ressort ; tout le pull bouge au battement
def image_fin(i, dos):
    t = i / IPS; f = TR.trait(t); e = TR.bat(t); B = MONI & (CC <= f); cle = b'f' + B.tobytes()
    if cle not in cache: cache.clear(); cache[cle] = red(np.repeat(masque(B)[..., None], 3, 2))
    m = cache[cle]; I = NU_ * (1 - m) + CR_ * m; Z = np.zeros((H, W), np.float32)
    bosse = lambda x, r, a, sx, sy: a * np.exp(-((GX - (x - C / 2)) ** 2 / sx + (GY - (R / 2 - r) * S) ** 2 / sy))
    if -3 < f < C + 3: Z += bosse(f, np.interp(f, np.arange(C), hm), 2.6, 16, 34)
    for p in PICS:
        if f >= p: Z += bosse(p, base - 12, 2.8, 60, 130) * e
    Z += bosse(C / 2, 84, 2.2, 420, 560) * e
    dzy, dzx = np.gradient(Z); dzx = dzx * q; dzy = dzy * q
    I = bilin(I, XX - Z * GX / 153 * q + dzx * 1.5, YY + Z * (GY - CY) / 153 * q + dzy * 1.5); lum = np.clip(1 + .42 * (dzx * .70 + dzy * .62), .45, 1.38)
    Image.fromarray((np.clip(I * lum[..., None], 0, 1) * 255).astype(np.uint8)).save(f'{dos}/{i:04d}.jpg', quality=94)
# ------------------------------------------------ les tuiles pour la suite (la boîte posée sur le tricot)
def finale(B, base): m = masque(B)[..., None]; return Image.fromarray((np.clip(base * (1 - m) + CR * m, 0, 1) * 255).astype(np.uint8))
B = SAPIN | TEXTE
for r, dc in BOULES: B[r:r + 2, C // 2 + dc - 1:C // 2 + dc + 1] = True
SANS = NU.copy(); bande = (gy[:, 0] < -34.8) & (gy[:, 0] > -42.6); y0, y1 = np.nonzero(bande)[0][[0, -1]]; a, b = int(cx(C // 2 - 11)), int(cx(C // 2 + 11)); dd = int(24 * k); SANS[y0:y1 + 1, a:b] = SANS[y0:y1 + 1, a - dd:b - dd]
finale(B, NU).save('../rendus/film/tuile.png'); finale(MONI, NU).save('../rendus/film/tuile_pouls.png'); finale(B & ~(TEXTE & ~SAPIN), NU).save('../rendus/film/tuile_fin.png'); finale(SAPIN, SANS).save('../rendus/film/tuile_cote.png'); Image.fromarray((SANS * 255).astype(np.uint8)).save('../rendus/film/tuile_nue.png')
# ------------------------------------------------ le son : des bips de moniteur, un cœur, un aimant. Rien d'autre
fe = 44100; son = np.zeros(int(TOTAL * fe) + 2 * fe); rng = np.random.default_rng(4)
DO = 1046.5; AIR2 = [(0, 1, DO), (1, 1, DO), (2, 1, DO), (3, 1, DO), (4, 1, DO), (5, 1, SI), (6, 1, SI), (7, .5, SI), (7.5, .5, SI), (8, 1, RE), (9, 1, RE), (10, 1, DO), (11, 1, LA), (12, 1.6, SOL)]                # la fin de l'air, une coupe par temps
NOTES += [(TR.T1 + b * NOIRE, d * NOIRE * .62, f) for b, d, f in AIR2]
NOTES += [(TR.T2 + b * NOIRE, d * NOIRE * .62, f) for b, d, f in AIR[:-1]] + [(TR.T2 + 12 * NOIRE, 2.6 * NOIRE, SI)]           # la phrase reprend : la boîte s'ouvre
NOTES += [(h, d, f) for h, d, f in zip(TR.COEUR, (.15, .15, .17, .19, .75), (RE, RE, DO, LA, SOL))]                             # puis ralentit, une note par battement
def note(t, d, f, a, chute=95, att=.004):
    n = int((d + 5 / chute) * fe); x = np.arange(n) / fe; env = np.minimum(1, x / att) * np.where(x < d, 1, np.exp(-(x - d) * chute))
    s = (np.sin(2 * np.pi * f * x) + .22 * np.sin(4 * np.pi * f * x) + .10 * np.sin(6 * np.pi * f * x)) * env; j = int(t * fe); son[j:j + n] += (s * a)[:len(son) - j]
for t, d, f in NOTES: note(t, d, f, .28)
def boum(t, a):                                                  # du corps vers 200 Hz : s'entend sur un téléphone
    x = np.arange(int(.42 * fe)) / fe; f = 48 + 62 * np.exp(-x * 26); ph = 2 * np.pi * np.cumsum(f) / fe; s = ((.75 * np.sin(ph) + .5 * np.sin(2 * ph) + .3 * np.sin(4 * ph)) * np.exp(-x * 11) + .55 * np.sin(2 * np.pi * 215 * x) * np.exp(-x * 34)) * np.minimum(1, x / .004); j = int(t * fe); son[j:j + len(x)] += s * a
def bande(n, bas, haut):                                         # un souffle filtré entre deux fréquences
    s = np.fft.rfft(rng.normal(0, 1, n)); v = np.fft.rfftfreq(n, 1 / fe); s *= np.exp(-(np.maximum(0, bas - v) / (bas * .25)) ** 2 - (np.maximum(0, v - haut) / (haut * .25)) ** 2); y = np.fft.irfft(s, n); return y / (y.std() + 1e-9)
def ajoute(t, s): j = int(t * fe); son[j:j + len(s)] += s[:len(son) - j]
def carton(t, a, mat=1.0):
    """une boîte rigide pleine qu'on pose : le choc sourd, la caisse qui résonne, le grain du carton, la laine qui étouffe"""
    x = np.arange(int(.24 * fe)) / fe; at = np.minimum(1, x / .0015); s = .95 * np.sin(2 * np.pi * (96 + 40 * np.exp(-x * 60)) * x) * np.exp(-x * 24)
    for v, g, c in ((187, .62, 34), (268, .48, 42), (402, .34, 55), (655, .20, 80), (980, .10, 120)): s += g * mat * np.sin(2 * np.pi * v * x + v) * np.exp(-x * c)
    s += bande(len(x), 900, 3200) * .20 * mat * np.exp(-x * 150) + bande(len(x), 200, 700) * .22 * np.exp(-x * 48); ajoute(t, s * at * a)
    u = np.arange(int(.10 * fe)) / fe; ajoute(t - .085, bande(len(u), 500, 2600) * .055 * a * (u / .10) ** 1.6)               # le frottement juste avant qu'elle se pose
def souffle(t, d, a):                                            # le couvercle qui tourne, papier contre papier
    n = int(d * fe); u = np.arange(n) / n; ajoute(t, (bande(n, 700, 2200) * (1 - u) + bande(n, 1800, 5200) * u) * np.sin(np.pi * u) ** 1.5 * a)
def aimant(t, a):                                                # l'aimant du rabat qui lâche
    x = np.arange(int(.09 * fe)) / fe; s = bande(len(x), 1500, 6000) * np.exp(-x * 520) * .8 + np.sin(2 * np.pi * 1340 * x) * np.exp(-x * 120) * .5 + np.sin(2 * np.pi * 2310 * x) * np.exp(-x * 170) * .35 + np.sin(2 * np.pi * 240 * x) * np.exp(-x * 60) * .7; ajoute(t, s * a)
def grelot(t, a):                                                # des grelots, très légers
    x = np.arange(int(.22 * fe)) / fe; s = sum(np.sin(2 * np.pi * v * x + v) * np.exp(-x * c) for v, c in ((5230, 26), (6110, 30), (7380, 34), (8420, 40))) * .25 + bande(len(x), 5000, 9500) * np.exp(-x * 45) * .5; ajoute(t, s * np.minimum(1, x / .003) * a)
def aiguille(t, a): x = np.arange(int(.03 * fe)) / fe; ajoute(t, (np.sin(2 * np.pi * 2650 * x) * np.exp(-x * 260) + .5 * bande(len(x), 2000, 5000) * np.exp(-x * 420)) * a)
# 1. le début : un coeur bat sous les bips, puis le sapin monte la gamme avec le trait
for t in BIP: boum(t, .46); boum(t + .25, .30)
u = np.arange(int((TJ - .1) * fe)) / fe; ajoute(.1, sum(np.sin(2 * np.pi * v * u + v) for v in (196, 293.66, 392)) / 3 * (1 + .25 * np.sin(2 * np.pi * 3.8 * u)) * .085 * np.clip(u / 1.2, 0, 1) * (.35 + .65 * u / u[-1]) * np.clip((u[-1] - u) / .25, 0, 1))
t0 = TJ - 6 * NOIRE
for k, f in enumerate((SOL, LA, SI, RE)): note(t0 - (4 - k) * NOIRE / 2, .055, f, .20 + .02 * k, 30)
note(t0, .10, 2 * SOL, .24, 9); grelot(t0, .22); boum(t0, .40)                                                                  # l'étoile, tout en haut
for k, f in enumerate((RE, SI, SOL)): note(t0 + (k + 1) * NOIRE / 2, .055, f, .20 - .03 * k, 26)
for k in range(10): aiguille(TT + .55 * (k + .5) / 10, .11)                                                                     # JOYEUX NOËL : une maille par lettre
# 2. la boîte : posée trois fois, puis ouverte
for b, a in ((0, .40), (1, .44), (2, .60)): carton(TR.T1 + b * NOIRE, a)
carton(TR.T1 + 14 * NOIRE, .46); aimant(TR.T2, .34); souffle(TR.T2 + .05, .34, .050); souffle(TR.T2 + 1.1 * NOIRE, .42, .060); carton(TR.T2 + 3 * NOIRE, .62, .55)
# 3. la reprise prend de l'ampleur : une basse et des grelots légers
for k in range(16): grelot(TR.T2 + k * NOIRE, .085 if k % 2 else .13)
for k, v in enumerate((196, 293.66, 196, 293.66, 196, 293.66, 196, 293.66)): note(TR.T2 + 2 * k * NOIRE, .16, v, .15, 14)
# 4. la fin : le coeur mène, la musique ralentit avec lui
for k, h in enumerate(TR.COEUR): a = (.74, .78, .84, .90, .96, .84, .70)[k]; boum(h, a); boum(h + .25, a * .62)
for h, v in zip(TR.COEUR, (293.66, 293.66, 261.63, 293.66, 196)): note(h, .22, v, .13, 7)
note(TR.COEUR[4], .5, SOL / 2, .10, 2.2); note(TR.COEUR[6], .085, SOL, .20)                                                    # un tout dernier bip
son = son[:int(TOTAL * fe)]; g = int(.031 * fe); echo = np.zeros_like(son); echo[g:] = son[:-g] * .16; son = np.tanh((son + echo) * 1.3); fin = int(.30 * fe); son[-fin:] *= np.linspace(1, 0, fin)
with wave.open('../rendus/film/noel.wav', 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(fe); w.writeframes((son * 31000).astype('<i2').tobytes())
print('TEMPS trait %.2f bips %s sapin %.2f a %.2f cime %.2f colonnes %s texte %.2f TJ %.2f T1 %.2f T2 %.2f TF %.2f total %.2f' % (T1, [round(v, 2) for v in BIP], T2, T2 + D2, passe(cime), (PG, cime, PD), TT, TJ, TR.T1, TR.T2, TR.TF, TOTAL))
if '--son' not in sys.argv:
    dos = '../rendus/film/noel_fin'; os.makedirs(dos, exist_ok=True); part = [int(v) for v in os.environ.get('PART', '0/1').split('/')]
    L = [i for i in range(round(TR.T1 * IPS))] + [i for i in range(round(TR.LARGE * IPS), round(TOTAL * IPS))]
    for i in (essai or L[part[0] * len(L) // part[1]:(part[0] + 1) * len(L) // part[1]]): image(i) if i < round(TR.T1 * IPS) else image_fin(i, dos)
print('ok')
