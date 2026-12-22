"""Pose chaque photo de fin_rendu.py sur la laine. python3 fin_compo.py [plans] -> rendus/film/fin_pose/<plan>.png (grain et halo ajoutés par montage.py)"""
import json, sys, os
from toile import *                                                                         # la toile de laine et sa lecture
O = F + 'fin/'; S = F + 'fin_pose/'; os.makedirs(S, exist_ok=True); CAMS = json.load(open(O + 'cameras.json')); FONDS = {}
def macro(n, w_, h_):
    c = CAMS[n]; p, r, u, f = c['p'], c['r'], c['u'], c['f']; YY, XX = np.mgrid[0:h_, 0:w_].astype(np.float32); X = (XX - w_ / 2 + .5) / w_ * 36 / c['foc']; Y = -(YY - h_ / 2 + .5) / w_ * 36 / c['foc']
    d = [f[k] + r[k] * X + u[k] * Y for k in range(3)]; lam = -p[2] / np.minimum(d[2], -.02); lam = np.minimum(lam, 400); x = p[0] + d[0] * lam; y = p[1] + d[1] * lam - (5 if n.startswith('barre') else 9)
    s = np.sqrt((lam * 36 / c['foc'] / w_ * PC / 2) ** 2 + (c['ouv'] * np.abs(lam - c['D']) / c['D'] / 4 * PC) ** 2); cx, cy = x * PC + 1.5 * w - .5, OY + h / 2 - y * PC - .5
    I = np.zeros((h_, w_, 3), np.float32); L = np.clip(np.log(np.maximum(s, SIG[0])), np.log(SIG[0]), np.log(SIG[-1])); G = np.log(SIG)
    for j, (N, NF, ra) in enumerate(NIV):
        po = np.interp(L, G, np.eye(4)[j])
        if po.max() > 0: I += lire(NF, (cx + .5) / ra - .5, (cy + .5) / ra - .5) * po[..., None]
    return I * .8
for n in (sys.argv[1].split(',') if len(sys.argv) > 1 else sorted(CAMS)):
    B = Image.open(O + n + '.png').convert('RGBA'); a = np.asarray(B, np.float32) / 255
    I = macro(n, *B.size) if CAMS[n]['ouv'] else np.asarray(o(FONDS.get(n, 'tuile_fin')).resize(B.size, Image.LANCZOS), np.float32) / 255
    I = I * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]; Image.fromarray((np.clip(I, 0, 1) * 255).astype(np.uint8)).save(S + n + '.png')
print('ok')
