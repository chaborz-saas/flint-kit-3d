"""La fin du film en photos : boîte vue du dessus et gros plans. Blender -b -P fin_rendu.py ; PLANS=pose1,ouverte ; ECH=50 pour un essai.
Aucun objet ne vole : chaque plan est une photo, le mouvement vient du montage."""
import bpy, sys, os, math, time, json; ICI = os.path.dirname(os.path.abspath(__file__)); D = os.path.dirname(ICI); sys.path[:0] = [ICI, os.path.join(D, '..', 'kit')]
from mathutils import Vector, Matrix; import flint
sc = flint.studio(); BR = flint.bracelet(sc, .92); B = flint.boite(sc); R = B['racine']; flint.range_dans_boite(sc, BR, B)                      # le bracelet v18 dans son logement
BRX = [o for o in BR.children_recursive if o.type == 'MESH']; CACHE = {o.name: o.hide_render for o in BRX}
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, .95, .92, 1)
bpy.ops.mesh.primitive_plane_add(size=400); sol = bpy.context.object; sol.is_shadow_catcher = True; m = bpy.data.materials.new('laine'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.30, .02, .018, 1); m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; sol.data.materials.append(m)
def aire(n, l, h, c=(1, 1, 1)):
    d = bpy.data.lights.new(n, 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y, d.color = l, h, c; o = bpy.data.objects.new(n, d); sc.collection.objects.link(o); return o
def met(o, p, v, e): o.location = p; o.rotation_euler = (Vector(v) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); o.data.energy = e; o.hide_render = e <= 0
cle = aire('cle', 9, 9, (1, .96, .91)); haut = aire('haut', 46, 30); raie = aire('raie', 10, 46)
ex = bpy.data.collections.new('sauf_laine'); ex.objects.link(sol); [setattr(c.light_linking, 'link_state', 'EXCLUDE') for c in ex.collection_objects]
for l in (haut, raie): l.light_linking.receiver_collection = ex                                          # une seule ombre sur la laine, celle de la lampe principale
seul = bpy.data.collections.new('bracelet_seul'); [seul.objects.link(o) for o in BRX]; eclat = aire('eclat', 4, 12, (1, .97, .93)); eclat.light_linking.receiver_collection = seul; eclat.hide_render = True   # la lumière qui bat sur le bracelet
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.clip_start = .5; cam.clip_end = 2000
sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in pr.devices]; sc.cycles.device = 'GPU'
sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'; sc.cycles.denoising_use_gpu = True; sc.cycles.max_bounces = 4; sc.render.use_persistent_data = True
sc.render.film_transparent = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.resolution_percentage = int(os.environ.get('ECH', 100))
CAMS = {}
def camera(nom, cible, dist, el, az, foc, ouv=0, vise=None):
    e, a = math.radians(el), math.radians(az); h = Vector((-math.sin(a), math.cos(a), 0)); r = Vector((math.cos(a), math.sin(a), 0)); f = Vector((h.x * math.cos(e), h.y * math.cos(e), -math.sin(e))); u = r.cross(f); p = Vector(cible) - dist * f
    co.matrix_world = Matrix(((r.x, u.x, -f.x, p.x), (r.y, u.y, -f.y, p.y), (r.z, u.z, -f.z, p.z), (0, 0, 0, 1))); cam.lens = foc; net = (Vector(vise) - p).dot(f) if vise else dist
    cam.dof.use_dof = ouv > 0; cam.dof.focus_distance = net; cam.dof.aperture_fstop = foc / 1000 / ouv if ouv else 8
    CAMS[nom] = dict(p=list(p), r=list(r), u=list(u), f=list(f), foc=foc, D=net, ouv=ouv)
def montre(v):
    for o in BRX: o.hide_render = CACHE[o.name] or not v
def dessus(nom, x, y, rot, rabat=0, couvercle=0):
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1350; sc.cycles.samples = 40; bg.inputs[1].default_value = .22; sc.view_settings.exposure = .05
    R.location = (x, y, 0); R.rotation_euler = (0, 0, math.radians(rot)); B['ouvre'](rabat, couvercle); montre(couvercle > 20)
    met(cle, (-44, 40, 92), (0, y, 0), 5.2e4); met(haut, (26, 60, 96), (0, y, 3), 1.5e4); met(raie, (0, 0, 60), (0, 0, 0), 0); camera(nom, (0, 0, 0), 130, 90, 0, 130)
def barre(nom, k):
    sc.render.resolution_x, sc.render.resolution_y = 720, 900; sc.cycles.samples = 48; bg.inputs[1].default_value = .16; sc.view_settings.exposure = .35
    R.location = (0, 0, 0); R.rotation_euler = (0, 0, 0); B['ouvre'](0, 0); montre(False); x = (-5.70, -1.90, 1.90, 5.70)[k]
    met(cle, (x - 26, -40, 34), (x, -8, 2), 1.5e4); met(haut, (x, 40, 40), (x, -4, 3), 1.6e3); met(raie, (0, 0, 60), (0, 0, 0), 0); camera(nom, (x, -8.2, 1.75), 19.5, 24, 0, 135, .75, (x, -8.22, 1.6))
def reflet(nom, s):
    sc.render.resolution_x, sc.render.resolution_y = 720, 900; sc.cycles.samples = 24; bg.inputs[1].default_value = .10; sc.view_settings.exposure = .35
    R.location = (0, 0, 0); R.rotation_euler = (0, 0, 0); B['ouvre'](0, 0); montre(False); met(cle, (-60, 30, 40), (0, 0, 3), 1.1e4); met(haut, (0, 0, 60), (0, 0, 0), 0)
    X = -34 + 68 * s; met(raie, (X, 44, 34), (X * .2, 2, 4), 3.0e3); camera(nom, (.4 + .5 * s, 1.6, 3.95), 40 - 1.5 * s, 44, -17 + 3 * s, 118, 1.1, (0, 4.4, 3.95))
P = dict(pose1=lambda n: dessus(n, -2.6, -21.5, 13), pose2=lambda n: dessus(n, 1.6, -16.2, -8), pose3=lambda n: dessus(n, 0, -13.2, -1.6), ouverte=lambda n: dessus(n, 0, -8.6, .7, -17, 192))
for k in range(4): P['barre%d' % k] = lambda n, k=k: barre(n, k)
def gros(nom, cible, larg, el, az, ouv, net=None, s=.5, rai=0, k=1.9e4):
    """gros plan dans la boîte ouverte ; larg = largeur du cadre en cm"""
    sc.render.resolution_x, sc.render.resolution_y = 720, 900; sc.cycles.samples = 32; bg.inputs[1].default_value = .16; sc.view_settings.exposure = .35
    R.location = (0, 0, 0); R.rotation_euler = (0, 0, 0); B['ouvre'](-13, 192); montre(True); x, y, z = cible
    met(cle, (x - 30, y + 26, 44), cible, k); met(haut, (x + 20, y + 40, 60), cible, 5e3); X = -30 + 60 * s; met(raie, (x + X, y + 34, 36), cible, rai); camera(nom, cible, larg * 120 / 36, el, az, 120, ouv, net)
NR = 26
# l'ouverture, image par image, au même endroit que la boîte ouverte
for n, (ra, co_, ro) in dict(ouvre0=(0, 0, .7), ouvre1=(78, 3, 1.1), ouvre2=(20, 52, .3), ouvre3=(8, 104, .9)).items(): P[n] = lambda n, ra=ra, co_=co_, ro=ro: dessus(n, 0, -8.6, ro, ra, co_)
# le bracelet dans son logement : la lumière glisse dessus
for k in range(NR): P['bijou%02d' % k] = lambda n, k=k: gros(n, (3.07, -2.75 + .5 * k / (NR - 1), 3.2), 9.4 - .7 * k / (NR - 1), 60, -16 + 4 * k / (NR - 1), .8, (3.07, -4.4, 3.3), k / (NR - 1), 7e3, 1.7e4)
P['corps'] = lambda n: gros(n, (-.7, 13.5, .8), 13.6, 58, -6, .9, (-1.0, 13.5, 1.0), .5, 0, 3.0e4)
P['cadre'] = lambda n: gros(n, (3.75, -4.5, 3.3), 4.6, 38, 30, .45, (4.3, -5.0, 3.35), .62, 1.1e4, 2.6e4)
P['plateau'] = lambda n: (dessus(n, 0, -8.6, .7, -17, 192), camera(n, (0, -8.6, 3.3), 60, 90, 0, 60 * 36 / 17.5))
P['coeur'] = lambda n: (dessus(n, 0, -8.6, .7, -17, 192), camera(n, (3.45, -11.5, 3.3), 60, 90, 0, 60 * 36 / 7.0))
def arriere(nom, x, larg, el, az, ouv=.8):
    sc.render.resolution_x, sc.render.resolution_y = 720, 900; sc.cycles.samples = 40; bg.inputs[1].default_value = .16; sc.view_settings.exposure = .35
    R.location = (0, 0, 0); R.rotation_euler = (0, 0, math.pi); B['ouvre'](0, 0); montre(False); met(cle, (x - 26, -40, 34), (x, -8, 2), 1.6e4); met(haut, (x, 40, 40), (x, -4, 3), 1.6e3); met(raie, (0, 0, 60), (0, 0, 0), 0); camera(nom, (x, -8.2, 2.0), larg * 120 / 36, el, az, 120, ouv)
P['dos'] = lambda n: arriere(n, -2.6, 9.6, 22, 10)
def coin(nom):
    barre(nom, 3); met(cle, (24, -34, 9), (7, -8, 3), 1.5e4); camera(nom, (7.0, -8.2, 3.0), 3.1 * 135 / 36, 20, -20, 135, .16, (7.15, -8.22, 3.2))
P['coin'] = coin
def logo(nom, s):
    """le FLINT argent du couvercle, de tout près : la lumière glisse dessus"""
    reflet(nom, .36 + .34 * s); sc.cycles.samples = 40; camera(nom, (.15 * s, 5.95, 3.95), (5.6 - .3 * s) * 118 / 36, 48, 13, 118, .32, (0, 5.95, 3.95))
for k in range(13): P['logo%02d' % k] = lambda n, k=k: logo(n, k / 12)
def bat(n, base, x, y, w=2.4e4):
    """le même plan, au moment du battement : une lampe rasante ne touche que le bracelet"""
    P[base](n); met(eclat, (x + 15, y - 13, 19), (x, y, 3), w)
P['ouverte_lum'] = lambda n: bat(n, 'ouverte', 3.1, -12.6, 4.2e4)
P['coeur_lum'] = lambda n: bat(n, 'coeur', 3.1, -12.6)
P['cadre_lum'] = lambda n: bat(n, 'cadre', 3.1, -4.2)
for k in range(NR): P['reflet%02d' % k] = lambda n, k=k: reflet(n, k / (NR - 1))
if __name__ == '__main__':
    O = D + '/rendus/film/fin'; os.makedirs(O, exist_ok=True); t0 = time.time(); L = os.environ.get('PLANS'); L = L.split(',') if L else list(P); J = O + '/cameras.json'
    if os.path.exists(J): CAMS.update(json.load(open(J)))
    for n in L:
        f = '%s/%s.png' % (O, n)
        if os.path.exists(f) and not os.environ.get('PLANS'): continue
        eclat.hide_render = True; P[n](n); sc.render.filepath = f; bpy.ops.render.render(write_still=True); print('IMG', n, '%.1f' % (time.time() - t0), flush=True); json.dump(CAMS, open(J, 'w'))
    print('FILM fini', flush=True)
