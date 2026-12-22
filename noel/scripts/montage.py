"""Le film monté : le pull (film_noel.py), puis les photos de la boîte, une coupe par temps de Jingle Bells. Ajoute le grain et le halo de pellicule.
python3 montage.py -> rendus/film/montage/%04d.jpg"""
import numpy as np, os, sys, trajet as T; from PIL import Image, ImageFilter
F = '../rendus/film/'; O = F + 'montage'; os.makedirs(O, exist_ok=True); W, H = 720, 900; IPS = 24; n0 = round(T.T1 * IPS); b = lambda k: round((T.T1 + k * T.NOIRE) * IPS); FIN = round(T.TOTAL * IPS); im = lambda t: round(t * IPS)
SUITE = [('pose1', 0), ('pose2', 1), ('pose3', 2), ('reflet', 4), ('barre0', 8), ('barre1', 9), ('barre2', 10), ('barre3', 11), ('logo', 12), ('ouvre0', 14),          # la boîte arrive
         ('ouvre1', 16), ('ouvre2', 17), ('ouvre3', 18), ('ouverte', 19), ('corps', 20), ('plateau', 22), ('bijou', 24), ('cadre', 28), ('coeur', 30)]              # elle s'ouvre, le bracelet
PLAN = [(n, b(k), b(SUITE[j + 1][1]) if j + 1 < len(SUITE) else im(T.TF)) for j, (n, k) in enumerate(SUITE)] + [('bat1', im(T.TF), im(T.COEUR[1])), ('bat2', im(T.COEUR[1]), im(T.LARGE)), ('large', im(T.LARGE), FIN)]
mem = {}
def ouvre(p, mode='RGB'):
    if p not in mem:
        if len(mem) > 6: mem.clear()
        mem[p] = Image.open(p).convert(mode)
    return mem[p]
def cadre(I, z, cx=.5, cy=.5):
    w, h = I.size; l, t = w / z, h / z; x, y = min(max(cx * w - l / 2, 0), w - l), min(max(cy * h - t / 2, 0), h - t); return I.resize((W, H), Image.LANCZOS, box=(x, y, x + l, y + t))
photo = lambda n, z=1.0, cx=.5, cy=.5: cadre(ouvre(F + 'fin_pose/' + n + '.png'), z, cx, cy)
arr = lambda I: np.asarray(I, np.float32) / 255; img = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
def eclaire(n, k, amb, z=1.0, cx=.5, cy=.5):
    """le même plan entre repos et battement : k = lumière du bracelet, amb = lumière ambiante"""
    k = k * dict(cadre=.30, coeur=.62)[n]; a, l = arr(photo(n, z, cx, cy)), arr(photo(n + '_lum', z, cx, cy))                                       # le tissu reste noir, c'est le métal qui prend la lumière
    return img((a + (l - a) * k) * amb)
yy, xx = np.mgrid[0:H, 0:W]; RAY = np.clip((np.hypot((xx / W - .5) * 1.0, (yy / H - .60) * 1.05) - .20) / .42, 0, 1)[..., None].astype(np.float32)
def premult(p):
    if p not in mem: a = np.asarray(Image.open(p).convert('RGBA'), np.float32) / 255; mem[p] = [Image.fromarray(c, 'F') for c in (*(a[..., :3] * a[..., 3:]).transpose(2, 0, 1), a[..., 3])]
    return mem[p]
def large(i):
    """la ligne de vie se tricote, passe sous la boîte et ressort ; la lumière baisse et chaque battement la ramène"""
    t = i / IPS; e = T.bat(t); u = (t - T.LARGE) / (T.TOTAL - T.LARGE); z = (1 + .15 * u * u * (3 - 2 * u)) * (1 + .014 * e); cy = .5 + .055 * u
    L = .86 - .60 * T.dx(T.COEUR[4] + .30, T.COEUR[6] + .2, t); lum = L + (1.04 - L) * .80 * e; I = arr(cadre(Image.open(F + 'noel_fin/%04d.jpg' % i).convert('RGB'), z, .5, cy)); P = []
    for n in ('ouverte', 'ouverte_lum'): P.append(np.stack([np.asarray(cadre(c, z, .5, cy), np.float32) for c in premult(F + 'fin/' + n + '.png')], -1))
    A = P[0][..., 3:]; I = I * (1 - A) * (1 - (1 - lum) * (.45 + .55 * RAY)) + (P[0][..., :3] + (P[1][..., :3] - P[0][..., :3]) * e * .55) * (1 - (1 - lum) * .55); return img(I)
def source(i):
    if i < n0: return Image.open(F + 'noel/%04d.jpg' % i).convert('RGB')
    for n, a, z in PLAN:
        if a <= i < z:
            u = (i - a) / (z - a); t = i / IPS; e = T.bat(t)
            if n in ('reflet', 'bijou'): return photo(n + '%02d' % round(u * 25))
            if n == 'logo': return photo('logo%02d' % round((1 - u) * 12))                                    # la lumière monte sur le FLINT argent
            if n.startswith('barre') or n in ('corps', 'plateau'): return photo(n, 1 + (.035 if n.startswith('barre') else .055) * u)
            if n == 'cadre': return eclaire(n, .5 - .5 * np.cos(np.pi * u), 1, 1 + .04 * u)                  # la lumière monte sur le métal
            if n == 'coeur': return eclaire(n, 0, 1 - .45 * u, 1 + .05 * u)                                   # elle s'éteint, on attend
            if n == 'bat1': return eclaire('coeur', e, .55 + .50 * e, 1.05 + .03 * e + .03 * u)               # premier battement
            if n == 'bat2': return eclaire('coeur', e, .55 + .50 * e, 1.62 + .05 * e + .05 * u, .47, .60)     # deuxième, plus près
            if n == 'large': return large(i)
            return photo(n)
rng = np.random.default_rng(7); G = [np.asarray(Image.fromarray((rng.normal(0, 1, (H + 64, W + 64)) * 40 + 128).clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.6)), np.float32) / 40 - 3.2 for _ in range(6)]
def fini(I, i):
    a = np.asarray(I, np.float32) / 255; q = I.resize((W // 4, H // 4), Image.BOX); hal = np.clip(np.asarray(q, np.float32) / 255 - .62, 0, 1); hal = np.asarray(Image.fromarray((hal * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR), np.float32) / 255
    a = 1 - (1 - a) * (1 - hal * np.array([.42, .20, .14], np.float32)); k = i // 2; x, y = (k * 37) % 64, (k * 23) % 64; g = G[k % 6][y:y + H, x:x + W, None]; l = a.mean(-1, keepdims=True); a = a + g * .020 * (1 - .55 * l)          # grain plus présent dans les noirs, change une image sur deux
    a = a * .985 + .010; return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
if __name__ == '__main__':
    L = [int(v) for v in sys.argv[1].split(',')] if len(sys.argv) > 1 else None
    if not L: [os.remove(O + '/' + f) for f in os.listdir(O)]; L = range(FIN)
    for i in L: fini(source(i), i).save(O + '/%04d.jpg' % i, quality=95)
    print('montage ok', FIN, 'images', [(n, a) for n, a, _ in PLAN])
