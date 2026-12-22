"""Tous les temps du film de Noël, comptés en noires de Jingle Bells. Changer un temps ici change l'image et le son ensemble."""
import math
IPS = 24; LCAD = 36.0                                            # le cadre fait 36 x 45 cm de tricot, vu à la verticale
def dx(a, b, t): u = min(1, max(0, (t - a) / (b - a))); return u * u * u * (u * (6 * u - 15) + 10)
# le montage final, tout est compté en noires de Jingle Bells
NOIRE = .262; TJ = 5.25                                          # TJ : première note de l'air
T1 = TJ + 16 * NOIRE                                             # 2e phrase : la boîte arrive
T2 = T1 + 16 * NOIRE                                             # la phrase reprend : la boîte s'ouvre, le bracelet
TF = T2 + 16 * NOIRE                                             # la fin : l'air ralentit, une note par battement de coeur
COEUR = [TF + v for v in (0, .74, 1.74, 2.64, 3.56, 4.56, 5.52)] # les battements (les cinq premiers portent RE RE DO LA SOL)
LARGE = TF + 1.27; TOTAL = TF + 6.55                             # LARGE : retour à la vue du dessus, la ligne de vie se tricote
def bat(t):
    """force du battement à l'instant t (0 à 1) : boum, puis boum plus faible"""
    e = 0
    for h in COEUR:
        for d, a in ((0, 1.0), (.25, .55)):
            u = t - h - d
            if u >= 0: e = max(e, a * min(1, (u + .02) / .045) * math.exp(-u * 5.2))
    return e
def trait(t):
    """colonne atteinte par la ligne de vie à la fin (76 colonnes) : pic gauche sur DO, sous la boîte sur LA, pic droit sur SOL"""
    X = [LARGE, COEUR[2], COEUR[3], COEUR[4], COEUR[4] + .42]; Y = [0, 13, 38, 63, 80]
    if t <= X[0]: return -1
    for a, b, c, d in zip(X, X[1:], Y, Y[1:]):
        if t < b: return c + (d - c) * (t - a) / (b - a)
    return 80
