# -*- coding: utf-8 -*-
"""MODELOS 9 (rodar.ps1 modelos/ue_9_rodas.py -Editor; depois de ue_2_importar.py; pode repetir): conserta SM_<carro>_roda na propria Unreal, sem mexer nos materiais.
Tira os pedacos de suspensao que vieram grudados (saem para dentro do pneu e giram junto) e endireita o eixo de simetria do pneu. Depois: ue_6_aros.py e cidade/6_portas.py. RODAS_VER=1 so mede."""
import json, math, os, traceback, unreal
A = os.path.dirname(os.path.abspath(__file__)); E = unreal.EditorAssetLibrary; P = '/Game/Modelos/'; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a))); SO = os.environ.get('RODAS_VER') == '1'
GS, GQ, GE = unreal.GeometryScript_AssetUtils, unreal.GeometryScript_MeshQueries, unreal.GeometryScript_MeshEdits


def le(dm):
    vs = GQ.get_all_vertex_positions(dm, False); vs = next(x for x in vs if hasattr(x, 'convert_vector_list_to_array')) if isinstance(vs, tuple) else vs; ps = [(p.x, p.y, p.z) for p in vs.convert_vector_list_to_array()]
    ts = GQ.get_all_triangle_indices(dm, False); ts = next(x for x in ts if hasattr(x, 'convert_triangle_list_to_array')) if isinstance(ts, tuple) else ts; return ps, [(t.x, t.y, t.z) for t in ts.convert_triangle_list_to_array()]


def eixo(ps, ts):
    """eixo de simetria de uma peca redonda (inercia da area, Jacobi 3x3). Devolve (eixo com y > 0, graus fora do reto, area, centro)"""
    m = []; A = 0.0
    for t in ts:
        a, b, c = (ps[i] for i in t); u, v = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]; w = math.sqrt((u[1] * v[2] - u[2] * v[1]) ** 2 + (u[2] * v[0] - u[0] * v[2]) ** 2 + (u[0] * v[1] - u[1] * v[0]) ** 2) / 2; A += w
        for p, q in ((a, b), (b, c), (c, a)): m.append((w / 3, [(p[k] + q[k]) / 2 for k in range(3)]))
    A = A or 1e-9; ce = [sum(w * p[k] for w, p in m) / A for k in range(3)]; C = [[sum(w * (p[i] - ce[i]) * (p[k] - ce[k]) for w, p in m) / A for k in range(3)] for i in range(3)]; V = [[float(i == k) for k in range(3)] for i in range(3)]
    for _ in range(12):
        for p, q in ((0, 1), (0, 2), (1, 2)):
            if abs(C[p][q]) < 1e-12: continue
            h = .5 * math.atan2(2 * C[p][q], C[q][q] - C[p][p]); c, s = math.cos(h), math.sin(h)
            for k in range(3): x, y = C[k][p], C[k][q]; C[k][p], C[k][q] = c * x - s * y, s * x + c * y
            for k in range(3): x, y = C[p][k], C[q][k]; C[p][k], C[q][k] = c * x - s * y, s * x + c * y
            for k in range(3): x, y = V[k][p], V[k][q]; V[k][p], V[k][q] = c * x - s * y, s * x + c * y
    o = sorted(range(3), key=lambda k: C[k][k]); e = o[0] if C[o[1]][o[1]] - C[o[0]][o[0]] > C[o[2]][o[2]] - C[o[1]][o[1]] else o[2]; a = [V[k][e] for k in range(3)]; a = [-x for x in a] if a[1] < 0 else a
    return a, math.degrees(math.acos(min(1, a[1]))), A, ce


def ilhas(ps, ts):
    pai = {}
    def ac(x):
        while pai.setdefault(x, x) != x: pai[x] = pai[pai[x]]; x = pai[x]
        return x
    k = [tuple(round(c, 2) for c in p) for p in ps]
    for t in ts: a = ac(k[t[0]]); pai[ac(k[t[1]])] = a; pai[ac(k[t[2]])] = ac(a)
    r = {}
    for i, t in enumerate(ts): r.setdefault(ac(k[t[0]]), []).append(i)
    return list(r.values())


try:
    unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game/Modelos'], True); sai = {}
    for d in sorted({str(x).split('.')[0] for x in E.list_assets(P, True, False)}):
        if not d.endswith('_roda') or '/SM_' not in d: continue
        n = d.split('SM_')[-1][:-5]; sm = E.load_asset(d); dm = unreal.DynamicMesh(); lod = unreal.GeometryScriptMeshReadLOD(); lod.lod_type = unreal.GeometryScriptLODType.SOURCE_MODEL
        GS.copy_mesh_from_static_mesh_v2(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), lod) if hasattr(GS, 'copy_mesh_from_static_mesh_v2') else GS.copy_mesh_from_static_mesh(sm, dm, unreal.GeometryScriptCopyMeshFromAssetOptions(), lod)
        ps, ts = le(dm); I = ilhas(ps, ts); pneu = max(I, key=lambda i: eixo(ps, [ts[t] for t in i])[2]); PT = [ts[t] for t in pneu]; a, g0, *_r = eixo(ps, PT)      # o pneu e a peca de maior area
        if g0 > .03:
            q = unreal.MathLibrary.quat_find_between_vectors(unreal.Vector(*a), unreal.Vector(0, 1, 0)); unreal.GeometryScript_MeshTransforms.transform_mesh(dm, unreal.Transform(rotation=q.rotator())); ps, ts = le(dm)
        PT = [ts[t] for t in pneu]; vp = {v for t in PT for v in t}; y0 = min(ps[v][1] for v in vp); R = max(math.hypot(ps[v][0], ps[v][2]) for v in vp); tira = []; quais = []
        for i in I:
            if i is pneu: continue
            v = {x for t in i for x in ts[t]}; _a, g, ar, _c = eixo(ps, [ts[t] for t in i]); dentro = min(ps[x][1] for x in v) < y0 - 1.5
            volta = all(min(ps[x][k] for x in v) < -.3 * R and max(ps[x][k] for x in v) > .3 * R for k in (0, 2))
            if (g > 15 and ar > 100) or (dentro and not volta): tira += i; quais.append((round(g), round(ar)))      # suspensao, pinca de freio: nao giram com a roda
        if tira:
            GE.delete_triangles_from_mesh(dm, unreal.GeometryScript_List.convert_array_to_index_list(sorted(tira), unreal.GeometryScriptIndexType.TRIANGLE)); s_ = set(tira); ts2 = [x for k, x in enumerate(ts) if k not in s_]; assert dm.get_triangle_count() == len(ts2), n
        else: ts2 = ts
        f = eixo(ps, PT); cx = [(max(ps[v][k] for v in vp) + min(ps[v][k] for v in vp)) / 2 for k in range(3)]
        log(n, 'torta %.2f -> %.2f graus' % (g0, f[1]), 'raio %.1f' % R, 'pecas', len(I), 'tiradas (graus, area)', quais, 'triangulos', len(ts), '->', len(ts2), 'centro do pneu', [round(c, 2) for c in cx])
        sai[n] = dict(p=[[round(p[0] - cx[0], 2), round(p[1], 2), round(p[2] - cx[2], 2)] for p in ps], t=ts2, graus=round(f[1], 3))
        if f[1] > .2: log('  NAO GRAVEI', n, 'resultado estranho'); continue
        if SO: continue
        if abs(cx[0]) + abs(cx[2]) > .02: unreal.GeometryScript_MeshTransforms.translate_mesh(dm, unreal.Vector(-cx[0], 0, -cx[2]))
        o = unreal.GeometryScriptCopyMeshToAssetOptions(); o.enable_recompute_normals = False; o.enable_recompute_tangents = True; o.replace_materials = False; w = unreal.GeometryScriptMeshWriteLOD(); w.lod_index = 0; nm = len(sm.static_materials)
        GS.copy_mesh_to_static_mesh(dm, sm, o, w); assert len(sm.static_materials) == nm, n; E.save_loaded_asset(sm, False)
    json.dump(sai, open(A + '/rodas_unreal.json', 'w')); log('rodas ok', len(sai))
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()