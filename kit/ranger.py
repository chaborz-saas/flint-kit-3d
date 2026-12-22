"""Range le bracelet v18 comme dans la vraie boîte (vidéo du 5 décembre) : module à plat, sangle repliée à plat au-dessus. Rien n'est redessiné, la boucle est seulement aplatie."""
import bpy, math, re, numpy as np; from mathutils import Matrix, Vector
RIGIDES = ('boitier', 'cadre', 'verre', 'contacts', 'led')
def chemin(phi0, ymax, haut):
    """chemin de la sangle depuis le bord du module : (y vers l'extérieur, z), tangente, longueur"""
    ds = .01; S = np.arange(0, 9, ds)
    def trace(L1):
        if haut: ph = np.interp(S, [0, .55, 1.3, 2.1, L1, L1 + 2.2], [phi0, -5, 11, 0, -2, -180])
        else: ph = np.interp(S, [0, .35, 2.2], [phi0, -95, -180])
        r = np.radians(ph); return np.cumsum(np.cos(r)) * ds, np.cumsum(np.sin(r)) * ds, ph
    L = 3.0
    if haut:
        for L in np.arange(2.2, 6, .02):
            if trace(L)[0].max() >= ymax: break
    y, z, ph = trace(L); return S, y, z, ph
def ranger(R, ybout=5.5):
    bpy.context.view_layer.update(); obs = [o for o in R.children_recursive if o.type == 'MESH']; nom = lambda o: re.sub(r'[._\d]+$', '', o.name)
    def monde(o): a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', a); M = np.array(o.matrix_world); return a.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    P = np.concatenate([monde(o) for o in obs if nom(o) == 'sangle_B' or nom(o) == 'sangle_A_tissu_v']); yc, zc = (P[:, 1].min() + P[:, 1].max()) / 2, (P[:, 2].min() + P[:, 2].max()) / 2
    th = np.degrees(np.arctan2(P[:, 1] - yc, P[:, 2] - zc)); rh = np.hypot(P[:, 1] - yc, P[:, 2] - zc); T = np.arange(-180, 181, 3.); RO = np.array([np.median(rh[np.abs((th - t + 180) % 360 - 180) < 3]) for t in T])
    Y0, Z0 = yc + RO * np.sin(np.radians(T)), zc + RO * np.cos(np.radians(T)); C = {}
    for sg, lim in ((1, 1.95), (-1, 1.95)):
        k = [i for i in range(len(T)) if T[i] * sg >= 0]; k = k if sg > 0 else k[::-1]; k = [i for i in k if abs(T[i]) > 20 and Y0[i] * sg > 0 or abs(T[i]) > 90]; k0 = next(j for j, i in enumerate(k) if Y0[i] * sg > lim or abs(T[i]) > 60); k = k[k0:]
        d = np.hypot(np.diff(Y0[k]), np.diff(Z0[k])); s = np.r_[0, np.cumsum(d)]; te = abs(T[k[0]]); C[sg] = (te, np.abs(T[k]), s, Y0[k[0]], Z0[k[0]], *chemin(-te, (ybout - Y0[k[0]]) if sg > 0 else 0, sg > 0)); print('SANGLE', sg, 'bord', round(te), 'degrés, y %.2f z %.2f' % (Y0[k[0]], Z0[k[0]]), 'longueur', round(s[-1], 2))
    def mappe(p):
        """points (n,3) -> nouveaux points et rotation autour de x (degrés)"""
        q = p.copy(); rot = np.zeros(len(p)); t = np.degrees(np.arctan2(p[:, 1] - yc, p[:, 2] - zc)); r = np.hypot(p[:, 1] - yc, p[:, 2] - zc); n = r - np.interp(t, T, RO)
        for sg in (1, -1):
            te, TT, s, ye, ze, S, cy, cz, ph = C[sg]; m = (t * sg > te); a = np.abs(t[m]); u = np.interp(a, TT, s); y = np.interp(u, S, cy); z = np.interp(u, S, cz); f = np.radians(np.interp(u, S, ph))
            q[m, 1] = ye + sg * (y - np.sin(f) * n[m]); q[m, 2] = ze + z + np.cos(f) * n[m]; rot[m] = sg * (np.degrees(f) + a)
        return q, rot
    for o in obs:
        n = nom(o)
        if n.startswith(RIGIDES): continue
        if n in ('bouclette', 'fibres_libres') or o.data.users > 1 or n in ('anneau', 'coutures_attache'):
            c = monde(o).mean(0) if n in ('anneau', 'coutures_attache') else np.array(o.matrix_world.translation, float); q, a = mappe(c[None].astype(float)); o.matrix_world = Matrix.Translation(Vector(q[0])) @ Matrix.Rotation(math.radians(a[0]), 4, 'X') @ Matrix.Translation(-Vector(c)) @ o.matrix_world
        else:
            q, _ = mappe(monde(o).astype(float)); I = np.array(o.matrix_world.inverted()); q = q @ I[:3, :3].T + I[:3, 3]; o.data.vertices.foreach_set('co', q.astype(np.float32).ravel())
            if o.data.has_custom_normals: bpy.context.view_layer.objects.active = o; bpy.ops.mesh.customdata_custom_splitnormals_clear()
            o.data.update()
    bpy.context.view_layer.update()
