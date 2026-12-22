"""La boîte fermée, puis ouverte avec le bracelet dedans, et la carte à côté. Blender -b --factory-startup -P exemples/boite.py ; ECH=50 devant pour un essai."""
import sys, os; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, '..', 'kit')); import flint
S = os.path.join(ICI, '..', 'sorties')
sc = flint.studio(monde=.2, exposition=.1); br = flint.bracelet(sc); bo = flint.boite(sc, carte=True); flint.range_dans_boite(sc, br, bo); laine = flint.sol(sc)
flint.lampe(sc, (-44, 40, 92), (0, 0, 0), 9, 9, 5.2e4); flint.lampe(sc, (26, 60, 96), (0, 0, 3), 46, 30, 1.5e4, (1, 1, 1), sauf=[laine])       # une seule ombre au sol : celle de la première lampe
av = flint.lampe(sc, (-14, -46, 22), (0, -8, 2), 14, 14, 9e3, sauf=[laine])                                            # éclaire SLEEP / EFFORT / RECOVERY / NUTRITION
flint.montre(br, False); bo['carte'].hide_render = True; bo['ouvre'](0, 0); flint.camera(sc, (0, -.8, 2), 54, 40, -16, 85); flint.image(sc, S + '/boite-fermee.png', 900, 1125, 40)
av.hide_render = True; flint.montre(br, True); bo['ouvre'](-17, 192); c = bo['carte']; c.hide_render = False; c.location = (14.5, -3.5, .04); c.rotation_euler = (0, 0, -.16)                 # la carte est un objet à part : elle se déplace
flint.camera(sc, (4.6, 7.6, 0), 118, 90, 0, 112); flint.image(sc, S + '/boite-ouverte.png', 900, 1125, 40)
