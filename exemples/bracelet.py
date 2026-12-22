"""Le bracelet debout, lampe rasante. Blender -b --factory-startup -P exemples/bracelet.py ; ECH=50 devant pour un essai rapide."""
import sys, os; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, '..', 'kit')); import flint
S = os.path.join(ICI, '..', 'sorties')
sc = flint.studio(monde=.05); br = flint.bracelet(sc, .55); s = flint.sol(sc, (.012, .012, .013), z=-5.29, rugosite=.4)
flint.lampe(sc, (2, 26, 30), (0, 0, -2), 24, 24, 3.2e4); flint.lampe(sc, (40, 10, 6), (0, 0, -2.5), 30, 30, 9e3); flint.lampe(sc, (-14, -34, 12), (0, 0, -2), 18, 18, 2.4e4, sauf=[s])
flint.camera(sc, (0, -.1, -2.8), 24, 21, 118, 85, .22, (.6, .6, -.4)); flint.image(sc, S + '/bracelet.png', 900, 1125, 48)
