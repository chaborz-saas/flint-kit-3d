"""Une vraie petite vidéo : la lumière glisse sur le bracelet dans sa boîte. Blender -b --factory-startup -P exemples/video.py, puis python3 outils/video.py sorties/lumiere sorties/lumiere.mp4"""
import sys, os; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, '..', 'kit')); import flint
S = os.path.join(ICI, '..', 'sorties')
n = int(os.environ.get('N', 48)); sc = flint.studio(); br = flint.bracelet(sc); bo = flint.boite(sc); flint.range_dans_boite(sc, br, bo); bo['ouvre'](-17, 192); flint.sol(sc); v = (3.07, -2.75, 3.2)
flint.lampe(sc, (v[0] - 30, v[1] + 26, 44), v, 9, 9, 1.7e4); flint.lampe(sc, (v[0] + 20, v[1] + 40, 60), v, 46, 30, 5e3); raie = flint.lampe(sc, (0, 31, 36), v, 10, 46, 7e3)
def avant(u): flint.vise(raie, (v[0] - 30 + 60 * u, v[1] + 34, 36), v); flint.camera(sc, (v[0], v[1] + .5 * u, v[2]), (9.4 - .7 * u) * 120 / 36, 60, -16 + 4 * u, 120, .8, (3.07, -4.4, 3.3))
flint.film(sc, S + '/lumiere', n, avant, 720, 900, 24)
