"""La boîte FLINT aux vraies cotes (gabarit final, 160 x 160 x 40 mm). 1 unité = 1 cm, l'avant regarde vers -y.
B = construire(sc) ; B['ouvre'](rabat, couvercle) en degrés (0, 0 = fermée ; 90, 105 = grande ouverte)."""
import bpy, math, os
from mathutils import Vector
ICI = os.path.dirname(os.path.abspath(__file__)); T = lambda n: os.path.join(ICI, 'textures', n + '.png')
def img(n, donnee=False):
    i = bpy.data.images.load(T(n), check_existing=True); i.colorspace_settings.name = 'Non-Color' if donnee else 'sRGB'; return i
def papier(nom, tex=None, fini=None, creux=None, rug=.44, relief=.035):
    """papier noir mat pelliculé ; fini : rouge = argent à chaud, vert = vernis brillant, bleu = gaufrage"""
    m = bpy.data.materials.new(nom); m.use_nodes = True; k = m.node_tree; b = k.nodes['Principled BSDF']; N, L = k.nodes.new, k.links.new
    b.inputs['Base Color'].default_value = (.0125, .0125, .0132, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Specular IOR Level'].default_value = .38
    grain = N('ShaderNodeTexNoise'); grain.inputs['Scale'].default_value = 60; grain.inputs['Detail'].default_value = 2; co = N('ShaderNodeTexCoord'); L(co.outputs['Object'], grain.inputs['Vector'])
    bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = .05; bu.inputs['Distance'].default_value = .01; L(grain.outputs['Fac'], bu.inputs['Height']); L(bu.outputs['Normal'], b.inputs['Normal']); der = bu
    if tex: t = N('ShaderNodeTexImage'); t.image = img(tex); L(t.outputs['Color'], b.inputs['Base Color']); coul = t.outputs['Color']
    if fini:
        f = N('ShaderNodeTexImage'); f.image = img(fini, True); s = N('ShaderNodeSeparateColor'); L(f.outputs['Color'], s.inputs['Color'])
        mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(s.outputs['Red'], mx.inputs['Factor']); L(coul, mx.inputs[6]); mx.inputs[7].default_value = (.78, .78, .80, 1); L(mx.outputs[2], b.inputs['Base Color']); L(s.outputs['Red'], b.inputs['Metallic'])
        r = N('ShaderNodeMapRange'); r.inputs['To Min'].default_value = rug; r.inputs['To Max'].default_value = .24; L(s.outputs['Red'], r.inputs['Value']); L(r.outputs['Result'], b.inputs['Roughness'])
        L(s.outputs['Green'], b.inputs['Coat Weight']); b.inputs['Coat Roughness'].default_value = .055; b.inputs['Coat IOR'].default_value = 1.5
        b2 = N('ShaderNodeBump'); b2.inputs['Strength'].default_value = 1; b2.inputs['Distance'].default_value = relief; fl = N('ShaderNodeTexImage'); fl.image = img(fini + '_doux', True); s2 = N('ShaderNodeSeparateColor'); L(fl.outputs['Color'], s2.inputs['Color']); L(s2.outputs['Blue'], b2.inputs['Height']); L(der.outputs['Normal'], b2.inputs['Normal']); L(b2.outputs['Normal'], b.inputs['Normal']); L(b2.outputs['Normal'], b.inputs['Coat Normal']); der = b2
    if creux:
        c = N('ShaderNodeTexImage'); c.image = img(creux, True); b3 = N('ShaderNodeBump'); b3.invert = True; b3.inputs['Distance'].default_value = .035; L(c.outputs['Color'], b3.inputs['Height']); L(der.outputs['Normal'], b3.inputs['Normal']); L(b3.outputs['Normal'], b.inputs['Normal'])
    return m
def bloc(sc, nom, a, z, mats, faces=None, biseau=.03, parent=None, origine=(0, 0, 0)):
    """pavé de a à z ; faces : {'+z': (indice matière, axe u, axe v)} ; les axes sont signés, l'image remplit la face"""
    o = Vector(origine); (x0, y0, z0), (x1, y1, z1) = a, z
    v = [(x, y, q) for q in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    F = {'-z': (0, 2, 3, 1), '+z': (4, 5, 7, 6), '-y': (0, 1, 5, 4), '+y': (2, 6, 7, 3), '-x': (0, 4, 6, 2), '+x': (1, 3, 7, 5)}
    me = bpy.data.meshes.new(nom); me.from_pydata([Vector(p) - o for p in v], [], list(F.values())); uv = me.uv_layers.new(); ob = bpy.data.objects.new(nom, me); sc.collection.objects.link(ob); ob.location = o
    for m in mats: me.materials.append(m)
    lim = {'x': (x0, x1), 'y': (y0, y1), 'z': (z0, z1)}
    for p, (cle, ids) in zip(me.polygons, F.items()):
        if faces and cle in faces:
            i, u, w = faces[cle]; p.material_index = i
            for li, vi in zip(p.loop_indices, ids):
                c = dict(zip('xyz', v[vi])); g = lambda ax: ((c[ax[1]] - lim[ax[1]][0]) / (lim[ax[1]][1] - lim[ax[1]][0])) if ax[0] == '+' else 1 - ((c[ax[1]] - lim[ax[1]][0]) / (lim[ax[1]][1] - lim[ax[1]][0]))
                uv.data[li].uv = (g(u), g(w))
    if biseau: b = ob.modifiers.new('b', 'BEVEL'); b.width = biseau; b.segments = 2; b.limit_method = 'ANGLE'; b.harden_normals = True; me.polygons.foreach_set('use_smooth', [True] * 6)
    if parent: ob.parent = parent; ob.matrix_parent_inverse = parent.matrix_world.inverted()
    return ob
def contour(formes, n=40):
    """contours fermés en mm depuis le coin haut gauche du calage -> cm, repère de la boîte"""
    return [[((x - 73.9) / 10, (74.45 - y) / 10) for x, y in f] for f in formes]
def arc(cx, cy, r, a, b, n=20): return [(cx + r * math.cos(math.radians(a + (b - a) * i / n)), cy + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]
def construire(sc, carte=True):
    noir = papier('noir'); racine = bpy.data.objects.new('boite', None); sc.collection.objects.link(racine)
    vide = lambda n, p, par: (lambda e: (sc.collection.objects.link(e), setattr(e, 'location', p), setattr(e, 'parent', par), e)[-1])(bpy.data.objects.new(n, None))
    ch = vide('charniere', (0, 8.0, 3.95), racine); rb = vide('pli', (0, -16.0, 0), ch); bpy.context.view_layer.update()
    bloc(sc, 'dessous', (-8, -8, 0), (8, 8, .2), [noir, papier('dessous', 'dessous', 'dessous_finitions')], {'-z': (1, '-x', '+y')}, parent=racine)
    bloc(sc, 'dos', (-8, 8.0, 0), (8, 8.2, 3.95), [noir, papier('dos', 'dos', 'dos_finitions')], {'+y': (1, '-x', '+z')}, parent=racine)
    fl = papier('flanc', creux='flanc_creux_doux'); e = .2; X, Y, Z0, Z1 = 7.72, 7.68, .2, 3.72
    bloc(sc, 'flanc_g', (-X, -Y, Z0), (-X + e, Y, Z1), [noir, fl], {'-x': (1, '-y', '+z')}, parent=racine); bloc(sc, 'flanc_d', (X - e, -Y, Z0), (X, Y, Z1), [noir, fl], {'+x': (1, '+y', '+z')}, parent=racine)
    bloc(sc, 'flanc_av', (-X + e, -Y, Z0), (X - e, -Y + e, Z1), [noir], parent=racine); bloc(sc, 'flanc_ar', (-X + e, Y - e, Z0), (X - e, Y, Z1), [noir], parent=racine)
    bloc(sc, 'couvercle', (-8, -8, 3.75), (8, 7.97, 3.95), [noir, papier('couvercle', 'couvercle', 'couvercle_finitions', relief=.05)], {'+z': (1, '+x', '+y')}, parent=ch)
    bloc(sc, 'doublure', (-7.69, -8.0, 3.735), (7.69, 7.75, 3.752), [papier('doublure', 'doublure')], {'-z': (0, '+x', '-y')}, biseau=0, parent=ch)
    bloc(sc, 'rabat', (-8, -8.22, .26), (8, -8.02, 3.95), [noir, papier('rabat', 'rabat', 'rabat_finitions', 'rabat_creux_doux'), papier('rabat_dedans', 'rabat_dedans')], {'-y': (1, '+x', '+z'), '+y': (2, '+x', '-z')}, parent=rb)
    bloc(sc, 'pliure', (-7.98, -8.12, 3.88), (7.98, -7.85, 3.962), [noir], biseau=.01, parent=ch)
    # le calage noir, avec ses découpes
    H = 3.28; ca = bloc(sc, 'calage', (-7.39, -7.445, .25), (7.39, 7.445, H), [papier('mousse', rug=.85), papier('calage', 'calage')], {'+z': (1, '+x', '+y')}, biseau=0, parent=racine)
    fente = arc(84.2, 32.6, 12.6, 270, 90, 24)[::-1]; fente = arc(84.2, 32.6, 12.6, 90, 270) + arc(104.6, 20, 10, 180, 360) + arc(125, 32.6, 12.6, -90, 90)
    flacon = arc(95.8, 65.7, 3, 180, 270, 5) + arc(113.4, 65.7, 3, 270, 360, 5) + [(116.4, 92.8), (118.4, 98)] + arc(114.4, 134.7, 4, 0, 90, 5) + arc(94.8, 134.7, 4, 90, 180, 5) + [(90.8, 98), (92.8, 92.8)]
    for i, c in enumerate(contour([fente, flacon])):
        me = bpy.data.meshes.new('d'); n = len(c); me.from_pydata([(x, y, z) for z in ((H - 1.9, .35)[i], H + 1) for x, y in c], [], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(j, (j + 1) % n, (j + 1) % n + n, j + n) for j in range(n)]); d = bpy.data.objects.new('decoupe', me); sc.collection.objects.link(d); d.parent = racine; d.hide_render = True; d.display_type = 'WIRE'
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
        b = ca.modifiers.new('d%d' % i, 'BOOLEAN'); b.object = d; b.solver = 'EXACT'
    tranche = papier('carte_bord', rug=.6); tranche.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.42, .42, .42, 1); k = None      # la tranche du carton est claire : la carte se détache du calage
    if carte: k = bloc(sc, 'carte', (-3.7, -5.25, -.03), (3.7, 5.25, .03), [tranche, papier('carte', 'carte', rug=.5)], {'+z': (1, '+x', '+y')}, biseau=0); k.parent = racine; k.location = (3.35, -1.95, H + .06); k.rotation_euler = (math.radians(.25), 0, math.radians(-.8))
    def ouvre(rabat=0, couvercle=0): rb.rotation_euler = (math.radians(-rabat), 0, 0); ch.rotation_euler = (math.radians(-couvercle), 0, 0)
    return dict(racine=racine, ouvre=ouvre, couvercle=ch, rabat=rb, carte=k, H=H)
