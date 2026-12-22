"""Le studio 3D FLINT, pour Blender 4.5. 1 unité = 1 cm, z vers le haut.

    import sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
    import flint
    sc = flint.studio()                                   # scène vide, Cycles, carte graphique trouvée toute seule
    br = flint.bracelet(sc)                               # le bracelet v18 fermé, module en haut
    bo = flint.boite(sc); bo['ouvre'](-17, 192)           # la boîte, rabat et couvercle en degrés
    flint.range_dans_boite(sc, br, bo)                    # le bracelet dans son logement
    flint.sol(sc); flint.lampe(sc, (-30, 26, 44), (0, 0, 2), 9, 9, 2e4); flint.camera(sc, (0, 0, 2), 60, 50, -15, 85)
    flint.image(sc, 'essai.png', 720, 900, 32)
"""
import bpy, math, os, sys; from mathutils import Vector, Matrix
ICI = os.path.dirname(os.path.abspath(__file__)); DEPOT = os.path.dirname(ICI); sys.path.insert(0, ICI)
from boite import construire; import ranger as _ranger
BANDE = ('sangle_A_tissu_v17', 'sangle_A_bord_v17', 'sangle_B', 'sangle_lisiere_v17', 'bouclette_60', 'bouclette_70', 'bouclette_80', 'bouclette_90', 'bouclette_100', 'fibres_libres', 'coutures_attache', 'coutures_agrippant', 'sangle_velcro')

def studio(ips=24, monde=.16, exposition=.35):
    """scène vide, prête à rendre : Cycles, débruitage, rendu AgX contrasté"""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = ips
    sc.render.engine = 'CYCLES'; pr = bpy.context.preferences.addons['cycles'].preferences
    for genre in ('METAL', 'OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
        try: pr.compute_device_type = genre
        except TypeError: continue
        pr.get_devices(); d = [x for x in pr.devices if x.type == genre]
        if d: [setattr(x, 'use', x.type == genre) for x in pr.devices]; sc.cycles.device = 'GPU'; break
    c = sc.cycles; c.use_adaptive_sampling = False; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.caustics_reflective = c.caustics_refractive = False; sc.render.use_persistent_data = True
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = exposition
    w = bpy.data.worlds.new('monde'); sc.world = w; w.use_nodes = True; f = w.node_tree.nodes['Background']; f.inputs[0].default_value = (1, .95, .92, 1); f.inputs[1].default_value = monde; return sc

def bracelet(sc, teinte=.92):
    """le bracelet v18, fermé, module en haut (dessus à z = 0, bas de la boucle à z = -5,28). teinte : .36 presque noir, .92 noir de la boîte, 1 anthracite d'origine, ou (r, v, b)"""
    avant = set(sc.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(DEPOT, 'modeles', 'bracelet-v18.glb')); R = bpy.data.objects.new('bracelet', None); sc.collection.objects.link(R)
    for o in [o for o in sc.objects if o not in avant and o is not R and o.parent is None]: o.parent = R
    R.scale = (100 * sc.unit_settings.scale_length,) * 3; c = teinte if isinstance(teinte, tuple) else (teinte, teinte, teinte * 1.04)
    for m in {m for o in R.children_recursive if o.type == 'MESH' for m in o.data.materials if m and m.name.split('.')[0] in BANDE}:
        k = m.node_tree; e = k.nodes['Principled BSDF'].inputs['Base Color']; x = k.nodes.new('ShaderNodeMix'); x.name = 'teinte'; x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.clamp_result = False; x.inputs['Factor'].default_value = 1
        if e.is_linked: k.links.new(e.links[0].from_socket, x.inputs['A'])
        else: x.inputs['A'].default_value = e.default_value
        x.inputs['B'].default_value = (*c, 1); k.links.new(x.outputs['Result'], e)
    bpy.context.view_layer.update(); return R

def boite(sc, carte=False, vernis=.19):
    """la boîte 160 x 160 x 40 mm, l'avant vers -y. Renvoie racine, ouvre(rabat, couvercle), carte, H. Fermée (0, 0) ; à plat grande ouverte (-17, 192)"""
    B = construire(sc, carte)
    for m in {m for o in B['racine'].children_recursive if o.type == 'MESH' for m in o.data.materials if m}:
        b = m.node_tree and m.node_tree.nodes.get('Principled BSDF')
        if b: b.inputs['Coat Roughness'].default_value = vernis                      # vernis sélectif adouci : en miroir parfait, il fait faux
    return B

def range_dans_boite(sc, R, B):
    """aplatit la sangle du bracelet et le pose dans son logement, comme à la livraison"""
    _ranger.ranger(R); e = bpy.data.objects.new('logement', None); sc.collection.objects.link(e); e.parent = B['racine']; e.location = (3.07, -4.30, B['H'] - .10); e.scale = (.975,) * 3; R.parent = e; R.matrix_parent_inverse.identity(); bpy.context.view_layer.update(); return e

def montre(R, oui):
    """montre ou cache un bracelet entier"""
    for o in R.children_recursive:
        if o.type == 'MESH': o['cache'] = o.get('cache', int(o.hide_render)); o.hide_render = bool(o['cache']) or not oui

def matiere(nom, couleur, rugosite=.9, metal=0):
    m = bpy.data.materials.new(nom); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*couleur, 1); b.inputs['Roughness'].default_value = rugosite; b.inputs['Metallic'].default_value = metal; return m

def sol(sc, couleur=(.30, .02, .018), z=0, rugosite=1, ombre_seule=False):
    """un sol uni ; ombre_seule : ne garde que l'ombre, pour poser l'objet sur une vraie photo"""
    bpy.ops.mesh.primitive_plane_add(size=400, location=(0, 0, z)); o = bpy.context.object; o.name = 'sol'; o.is_shadow_catcher = ombre_seule; o.data.materials.append(matiere('sol', couleur, rugosite)); return o

def lampe(sc, place, vers, largeur, hauteur, force, couleur=(1, .96, .91), sauf=None, seulement=None):
    """boîte à lumière invisible. sauf / seulement : listes d'objets que cette lampe n'éclaire pas / éclaire seuls (garde une seule ombre au sol)"""
    d = bpy.data.lights.new('lampe', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y, d.color, d.energy = largeur, hauteur, couleur, force; o = bpy.data.objects.new('lampe', d); sc.collection.objects.link(o); vise(o, place, vers); o.visible_camera = False
    if sauf or seulement:
        c = bpy.data.collections.new('liaison'); [c.objects.link(x) for x in (sauf or seulement)]; o.light_linking.receiver_collection = c
        if sauf: [setattr(x.light_linking, 'link_state', 'EXCLUDE') for x in c.collection_objects]
    return o

def vise(o, place, vers): o.location = place; o.rotation_euler = (Vector(vers) - Vector(place)).to_track_quat('-Z', 'Y').to_euler()

def camera(sc, cible, distance, hauteur, azimut=0, focale=85, flou=0, net=None):
    """cible en cm ; hauteur 90 = vue du dessus ; azimut 0 = face à l'avant de la boîte. flou : diamètre d'ouverture en cm (0 = tout net), net : point de netteté"""
    co = sc.camera
    if not co: cam = bpy.data.cameras.new('camera'); co = bpy.data.objects.new('camera', cam); sc.collection.objects.link(co); sc.camera = co; cam.sensor_fit = 'HORIZONTAL'; cam.sensor_width = 36; cam.clip_start = .5; cam.clip_end = 2000
    e, a = math.radians(hauteur), math.radians(azimut); f = Vector((-math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), -math.sin(e))); r = Vector((math.cos(a), math.sin(a), 0)); u = r.cross(f); p = Vector(cible) - distance * f
    co.matrix_world = Matrix(((r.x, u.x, -f.x, p.x), (r.y, u.y, -f.y, p.y), (r.z, u.z, -f.z, p.z), (0, 0, 0, 1))); c = co.data; c.lens = focale; c.dof.use_dof = flou > 0; c.dof.focus_distance = (Vector(net) - p).dot(f) if net else distance; c.dof.aperture_fstop = focale / 1000 / flou if flou else 8; return co

def image(sc, fichier, l=720, h=900, passes=32, transparent=False):
    fichier = os.path.abspath(fichier); os.makedirs(os.path.dirname(fichier), exist_ok=True); r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = l, h, int(os.environ.get('ECH', 100)); sc.cycles.samples = passes
    r.film_transparent = transparent; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA' if transparent else 'RGB'; r.filepath = fichier; bpy.ops.render.render(write_still=True); print('IMAGE', fichier, flush=True)

def film(sc, dossier, n, avant, l=720, h=900, passes=24):
    """n images ; avant(u) règle la scène, u de 0 à 1. Reprend où il s'était arrêté. Ensuite : python3 outils/video.py dossier sortie.mp4"""
    for i in range(n):
        f = os.path.join(dossier, '%04d.png' % i)
        if not os.path.exists(f): avant(i / max(1, n - 1)); image(sc, f, l, h, passes)

doux = lambda u: u * u * u * (u * (6 * u - 15) + 10)                                # départ et arrivée en douceur
