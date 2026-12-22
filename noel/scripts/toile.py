"""La toile de laine : le tricot du film agrandi autour du cadre, en quatre niveaux de flou, pour poser une photo dessus."""
import numpy as np, sys, math, os; from PIL import Image, ImageFilter; import trajet as T
W, H = 720, 900; F = '../rendus/film/'; o = lambda n: Image.open(F + n + '.png').convert('RGB'); t0, tc, tn, tf = o('tuile'), o('tuile_cote'), o('tuile_nue'), o('tuile_fin'); w, h = t0.size; PC = w / T.LCAD
HAUT = 1000; BAS = 500; OY = 3 * HAUT
mir = lambda im: im.transpose(Image.FLIP_LEFT_RIGHT); CO = [(mir(tc), mir(tn)), (t0, tn), (mir(tc), mir(tn))]                                     # les côtés en miroir : même lumière et mêmes mailles à la jonction
CAN = Image.new('RGB', (3 * w, 3 * HAUT + h + BAS))
for i, (mo, un) in enumerate(CO):
    nu = un.crop((0, 0, w, HAUT)); hf = nu.transpose(Image.FLIP_TOP_BOTTOM); CAN.paste(mo, (i * w, OY)); CAN.paste(hf, (i * w, 2 * HAUT)); CAN.paste(nu, (i * w, HAUT)); CAN.paste(hf, (i * w, 0))
    CAN.paste(un.crop((0, 300, w, 300 + BAS)), (i * w, OY + h))
CANF = CAN.copy(); CANF.paste(tf, (w, OY)); SIG = [.55, 2.2, 6.0, 14.0]; NIV = []                                               # quatre flous, du net au lointain
for s, r in zip(SIG, (1, 2, 4, 8)):
    flou = lambda C_: np.asarray((C_.resize((C_.width // r, C_.height // r), Image.BOX) if r > 1 else C_).filter(ImageFilter.GaussianBlur(s / r)))
    NIV.append((flou(CAN), flou(CANF), r))
def lire(I, x, y):
    I = I.view()
    x = np.clip(x, 0, I.shape[1] - 1.01); y = np.clip(y, 0, I.shape[0] - 1.01); a = x.astype(int); b = y.astype(int); fx = (x - a)[..., None]; fy = (y - b)[..., None]
    return ((I[b, a] * (1 - fx) + I[b, a + 1] * fx) * (1 - fy) + (I[b + 1, a] * (1 - fx) + I[b + 1, a + 1] * fx) * fy).astype(np.float32) / 255
