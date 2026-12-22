"""Fabrique les fichiers 3D prêts à ouvrir à partir du kit. Blender -b --factory-startup -P outils/exporter.py
modeles/boite-fermee.glb, boite-ouverte.glb, carte-bienvenue.glb (en mètres, matières cuites en images) et modeles/FLINT-studio.blend (tout, textures comprises).
Le .blend garde le chemin des textures : pour le publier, lancer depuis un dossier neutre (/tmp/flint) avec HOME=/tmp."""
import bpy, sys, os, math, tempfile, shutil, numpy as np; ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, '..', 'kit')); import flint
M = os.path.abspath(os.path.join(ICI, '..', 'modeles')); TX = os.path.join(flint.ICI, 'textures'); TMP = tempfile.mkdtemp()
def lire(n): i = bpy.data.images.load(os.path.join(TX, n + '.png')); i.colorspace_settings.name = 'Non-Color'; w, h = i.size; a = np.empty(w * h * 4, np.float32); i.pixels.foreach_get(a); return a.reshape(h, w, 4)
def taille(a, h, w): y = (np.arange(h) + .5) * a.shape[0] / h; x = (np.arange(w) + .5) * a.shape[1] / w; return a[y.astype(int)][:, x.astype(int)]
def ecrire(n, a, donnee):
    h, w = a.shape[:2]; i = bpy.data.images.new(n, w, h, alpha=False); i.colorspace_settings.name = 'Non-Color' if donnee else 'sRGB'; b = np.ones((h, w, 4), np.float32); b[..., :3] = a; i.pixels.foreach_set(b.ravel()); i.filepath_raw = os.path.join(TMP, n + '.png'); i.file_format = 'PNG'; i.save(); return i
def normale(z, cm, larg):
    """relief (0 à 1, en cm de haut) -> carte de normales"""
    p = larg / z.shape[1]; gy, gx = np.gradient(z * cm / p); n = np.dstack([-gx, -gy, np.ones_like(z)]); return n / np.linalg.norm(n, axis=-1, keepdims=True) * .5 + .5
FINIS = dict(couvercle=('couvercle_finitions', None, .05), dessous=('dessous_finitions', None, .035), dos=('dos_finitions', None, .035), rabat=('rabat_finitions', 'rabat_creux_doux', .035), flanc=(None, 'flanc_creux_doux', .035), carte=(None, None, 0), calage=(None, None, 0), doublure=(None, None, 0), rabat_dedans=(None, None, 0))
def simple(m):
    """la même matière, avec seulement des images : ce que le format glb sait transporter"""
    n = m.name.split('.')[0]; k = m.node_tree; ancien = k.nodes['Principled BSDF']; rug = ancien.inputs['Roughness'].default_value if not ancien.inputs['Roughness'].is_linked else .44; base = tuple(ancien.inputs['Base Color'].default_value)[:3]
    k.nodes.clear(); b = k.nodes.new('ShaderNodeBsdfPrincipled'); o = k.nodes.new('ShaderNodeOutputMaterial'); k.links.new(b.outputs[0], o.inputs[0]); b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rug
    if n not in FINIS: return
    fini, creux, cm = FINIS[n]; pose = lambda im: (lambda t: (setattr(t, 'image', im), t)[-1])(k.nodes.new('ShaderNodeTexImage')); tex = os.path.exists(os.path.join(TX, n + '.png')); c = lire(n)[..., :3] if tex else None; relief = None
    if fini:
        f = taille(lire(fini), *c.shape[:2]); r = f[..., 0:1]; c = c * (1 - r) + .896 * r; mr = np.dstack([np.zeros_like(r), rug + (.24 - rug) * r, r]); t = pose(ecrire(n + '_metal', mr, True)); s = k.nodes.new('ShaderNodeSeparateColor'); k.links.new(t.outputs[0], s.inputs[0]); k.links.new(s.outputs[1], b.inputs['Roughness']); k.links.new(s.outputs[2], b.inputs['Metallic'])
        if f[..., 1].max() > .1: t = pose(ecrire(n + '_vernis', np.repeat(f[..., 1:2], 3, 2), True)); s = k.nodes.new('ShaderNodeSeparateColor'); k.links.new(t.outputs[0], s.inputs[0]); k.links.new(s.outputs[0], b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value = .19
        relief = taille(lire(fini + '_doux'), *c.shape[:2])[..., 2]
    if creux: z = lire(creux)[..., 0]; relief = -z if relief is None else relief - taille(z, *relief.shape)
    if tex: k.links.new(pose(ecrire(n + '_couleur', c, False)).outputs[0], b.inputs['Base Color'])
    if relief is not None and abs(relief).max() > .05: t = pose(ecrire(n + '_relief', normale(relief, cm, 16), True)); q = k.nodes.new('ShaderNodeNormalMap'); k.links.new(t.outputs[0], q.inputs['Color']); k.links.new(q.outputs[0], b.inputs['Normal'])
def glb(nom, racine):
    bpy.ops.object.select_all(action='DESELECT'); L = [racine] + list(racine.children_recursive)
    for o in L:
        if not o.hide_render and not o.name.startswith('decoupe'): o.hide_set(False); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(M, nom), export_format='GLB', use_selection=True, export_apply=True, export_image_format='AUTO', export_animations=False); print('GLB', nom, os.path.getsize(os.path.join(M, nom)) // 1000, 'ko', flush=True)
Q = os.environ.get('QUOI', 'glb blend')
if 'glb' in Q:
    sc = flint.studio(); B = flint.boite(sc, carte=True); c = B['carte']; [simple(m) for m in list(bpy.data.materials) if m.node_tree and 'Principled BSDF' in m.node_tree.nodes]
    B['racine'].scale = (.01,) * 3; bpy.context.view_layer.update(); w = c.matrix_world.copy(); c.parent = None; c.matrix_world = w; B['ouvre'](0, 0); glb('boite-fermee.glb', B['racine']); B['ouvre'](-17, 192); glb('boite-ouverte.glb', B['racine'])
    c.location = (0, 0, 0); c.rotation_euler = (0, 0, 0); glb('carte-bienvenue.glb', c)
if 'blend' in Q:
    sc = flint.studio(monde=.2, exposition=.1); r = lambda n: (lambda k: (sc.collection.children.link(k), k)[-1])(bpy.data.collections.new(n)); avant = set()
    def groupe(nom): k = r(nom); n = [o for o in sc.collection.objects if o not in avant]; [(k.objects.link(o), sc.collection.objects.unlink(o)) for o in n]
    B = flint.boite(sc, carte=True); br = flint.bracelet(sc); flint.range_dans_boite(sc, br, B); br.name = 'bracelet_range'; c = B['carte']; c.parent = None; c.location = (16.5, -3.5, .04); c.rotation_euler = (0, 0, -.16)
    for f, ra, co in ((1, 0, 0), (14, 88, 0), (48, -17, 192)):                                 # images 1 à 48 : elle s'ouvre
        B['ouvre'](ra, co); B['rabat'].keyframe_insert('rotation_euler', frame=f); B['couvercle'].keyframe_insert('rotation_euler', frame=f)
    groupe('boite, bracelet range et carte'); b2 = flint.bracelet(sc); b2.name = 'bracelet_porte'; b2.location = (-17, -1, 5.3); b2.rotation_euler = (0, 0, math.radians(28)); groupe('bracelet ferme')
    s = flint.sol(sc); flint.lampe(sc, (-44, 40, 92), (0, 0, 0), 9, 9, 5.2e4); flint.lampe(sc, (70, 20, 80), (0, 0, 3), 46, 30, 1.5e4, (1, 1, 1), sauf=[s]); flint.camera(sc, (0, 4.5, 1), 118, 42, -16, 85); groupe('decor')
    sc.frame_start, sc.frame_end = 1, 72; sc.frame_set(48); sc.render.resolution_x, sc.render.resolution_y = 1080, 1350; sc.cycles.samples = 32; bpy.ops.file.pack_all()
    for i in bpy.data.images: i.filepath = i.filepath_raw = '//' + os.path.basename(i.filepath or i.name)
    sc.render.filepath = '//sorties/'; bpy.context.preferences.filepaths.save_version = 0; f = os.path.join(M, 'FLINT-studio.blend'); bpy.ops.wm.save_as_mainfile(filepath=f, compress=True, relative_remap=False); print('BLEND', os.path.getsize(f) // 1000, 'ko', flush=True)
shutil.rmtree(TMP); print('EXPORT FINI', flush=True)
