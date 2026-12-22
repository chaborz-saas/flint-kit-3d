"""Le jacquard : 76 mailles de large, 128 rangs. 1 = crème, 0 = rouge."""
import numpy as np
L, H = 76, 128
LET = {'J': ['..###', '...#.', '...#.', '...#.', '...#.', '...#.', '#..#.', '#..#.', '.##..'], 'O': ['.###.'] + ['#...#'] * 7 + ['.###.'],
 'Y': ['#...#', '#...#', '#...#', '.#.#.', '..#..', '..#..', '..#..', '..#..', '..#..'], 'E': ['#####', '#....', '#....', '#....', '####.', '#....', '#....', '#....', '#####'],
 'U': ['#...#'] * 8 + ['.###.'], 'X': ['#...#', '#...#', '.#.#.', '.#.#.', '..#..', '.#.#.', '.#.#.', '#...#', '#...#'],
 'N': ['#...#', '##..#', '##..#', '#.#.#', '#.#.#', '#.#.#', '#..##', '#..##', '#...#'], 'L': ['#....'] * 8 + ['#####']}
def grille(ligne=True, texte=True):
    M = np.zeros((H, L), int); c = L // 2
    def pose(y, x, lignes):
        for i, l in enumerate(lignes):
            for j, k in enumerate(l):
                if k == '#' and 0 <= y + i < H and 0 <= x + j < L: M[y + i, x + j] = 1
    def frise(y, motif, pas, dec=0):
        for x in range(-pas, L + pas, pas): pose(y, x + dec, motif)
    dents = ['#.......', '##.....#', '###...##', '####.###', '########']
    def bord(y, haut=True):
        frise(y, dents[::-1] if haut else dents, 8, 2)
    flocon = ['...#...', '.#.#.#.', '..###..', '#######', '..###..', '.#.#.#.', '...#...']
    points = ['#...', '....', '..#.']
    # en haut : dents, flocons, points
    bord(3); frise(10, points, 4); frise(17, flocon, 12, 3); frise(28, points, 4); M[33, :] = 1; M[35, :] = 1
    # la ligne du pouls, qui monte en sapin et redescend
    base = 86; ep = 2
    tr = [(-2, base), (9, base), (11, base - 4), (13, base), (16, base), (19, base + 6), (30, 69), (23, 73), (34, 55), (28, 58), (37.4, 38)]
    for (x0, y0), (x1, y1) in (zip(tr[:-1], tr[1:]) if ligne else []):
        for s in np.linspace(0, 1, int(max(abs(x1 - x0), abs(y1 - y0)) * 4) + 1):
            x, y = int(round(x0 + (x1 - x0) * s)), int(round(y0 + (y1 - y0) * s))
            for dx in range(ep):
                for dy in range(ep):
                    if 0 <= y + dy < H and 0 <= x + dx < c: M[y + dy, x + dx] = 1
    M[36:96, c:] = M[36:96, :c][:, ::-1]                         # la droite est le miroir de la gauche
    # le texte
    mot = 'JOYEUX NOEL'; larg = 10 * 5 + 8 * 1 + 4; x = (L - larg) // 2; y = 99
    for ch in (mot if texte else ''):
        if ch == ' ': x += 3; continue
        pose(y, x, LET[ch]); 
        if ch == 'E' and mot.index('N') < 99 and x > c + 8: pose(y - 3, x, ['.#.#.'])
        x += 6
    bord(119, False)
    return M
if __name__ == '__main__':
    from PIL import Image
    m = grille(); im = Image.new('RGB', (L, H)); im.putdata([(240, 225, 200) if v else (190, 10, 25) for v in m.ravel()]); im.resize((L * 8, int(H * 8 * .76)), 0).save('../apercus/motif.png')
